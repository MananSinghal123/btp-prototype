/* Collects the Caliper summaries and gas measurements into results/RESULTS.md.
   Run after run.sh (or the individual steps): node scripts/summarize.js [--gwei 10] [--eth 3000]
   The gas price and ETH price only convert gas to dollars; change them to match the network. */
const fs = require('fs');
const path = require('path');

const R = path.join(__dirname, '..', 'results');
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i > 0 ? +process.argv[i + 1] : d; };
const gwei = arg('gwei', 10), ethUsd = arg('eth', 3000);
const usd = (gas) => '$' + (gas * gwei * 1e-9 * ethUsd).toFixed(2);
const fmt = (n) => Math.round(n).toLocaleString('en-US');
const read = (f) => (fs.existsSync(path.join(R, f)) ? fs.readFileSync(path.join(R, f), 'utf8') : null);

/* CPU and memory per round, from the process monitor tables that precede each
   "Finished round N (label)" line */
function resourceTables(file) {
    const log = read(file);
    if (!log) return {};
    const out = {};
    let rows = [];
    for (const l of log.replace(/\x1b\[[0-9;]*m/g, '').split('\n')) {
        const m = l.match(/Finished round \d+ \(([^)]+)\)/);
        if (m) { out[m[1]] = rows; rows = []; continue; }
        if (/^\| node /.test(l)) {
            const c = l.split('|').map(x => x.trim()).filter(Boolean);
            rows.push({ process: c[0].includes('hardhat') ? 'node' : 'caliper', cpuMax: parseFloat(c[1]), cpuAvg: parseFloat(c[2]) });
        }
    }
    return out;
}

/* the final "All test results" table of a Caliper log */
function caliperTable(file) {
    const log = read(file);
    if (!log) return null;
    const clean = log.replace(/\x1b\[[0-9;]*m/g, '');
    const tail = clean.slice(clean.lastIndexOf('All test results'));
    return tail.split('\n').filter(l => /^\| [a-z]/.test(l) && !l.startsWith('| Name')).map(l => {
        const c = l.split('|').map(s => s.trim()).filter(Boolean);
        return { name: c[0], succ: +c[1], fail: +c[2], send: +c[3], maxLat: +c[4], minLat: +c[5], avgLat: +c[6], tput: +c[7] };
    });
}

const out = [];
const say = (s = '') => out.push(s);
say('# MEVRES on Hyperledger Caliper: results\n');
say('Local Hardhat node, Caliper 0.6.0, one worker. Three block-time settings: automining (one block per');
say('transaction) at a fixed 50 TPS, a block every second at the maximum sustainable rate, and a block every');
say('12 seconds, as on Ethereum, at 5 TPS. CPU is the sum over the Hardhat node process and, separately, the');
say('Caliper processes that generate load; 100% is one fully used core. Memory could not be read by the monitor.');
say('Throughput and CPU describe this machine only. Latency under 12-second blocks is set by the block time.');
say(`Dollar figures assume ${gwei} gwei and $${ethUsd} per ETH.\n`);

const summary = { runs: {} };
for (const [file, key, title] of [['caliper-latency.log', 'automine', 'fixed 50 TPS send rate, automining'],
                                  ['caliper-throughput.log', 'block1s', 'maximum sustained throughput, 1-second blocks'],
                                  ['caliper-latency-12s.log', 'block12s', 'Ethereum-like 12-second blocks, 5 TPS']]) {
    const t = caliperTable(file);
    if (!t) continue;
    const res = resourceTables(file);
    say(`## Caliper: ${title}\n`);
    say('| Round | Succeeded | Failed | Send rate (TPS) | Throughput (TPS) | Avg latency (s) | Max latency (s) | Node CPU avg / max (%) | Caliper CPU avg (%) |');
    say('|---|---|---|---|---|---|---|---|---|');
    t.forEach(r => {
        const rr = res[r.name] || [];
        const nd = rr.find(x => x.process === 'node'), cl = rr.find(x => x.process === 'caliper');
        r.node = nd || null; r.caliper = cl || null;
        say(`| ${r.name} | ${r.succ} | ${r.fail} | ${r.send} | ${r.tput} | ${r.avgLat} | ${r.maxLat} | `
          + `${nd ? nd.cpuAvg.toFixed(1) + ' / ' + nd.cpuMax.toFixed(1) : '—'} | ${cl ? cl.cpuAvg.toFixed(1) : '—'} |`);
    });
    summary.runs[key] = t;
    say();
}

const off = read('offchain.json') && JSON.parse(read('offchain.json'));
if (off) {
    say(`## Off-chain cryptography (prototype code, ${off.iters} iterations per cell, Node ${off.node})\n`);
    say('| Committee n | Threshold t+1 | Operation | Mean (ms) | p95 (ms) | CPU per op (ms) |');
    say('|---|---|---|---|---|---|');
    off.rows.forEach(r => say(`| ${r.n} | ${r.t + 1} | ${r.op} | ${r.mean.toFixed(3)} | ${r.p95.toFixed(3)} | ${r.cpuMsPerOp.toFixed(3)} |`));
    say();
    summary.offchain = off;
}

const ops = ['swap-unprotected', 'commit', 'report', 'settle', 'rebalance'];
const gas = Object.fromEntries(ops.map(o => [o, read(`gas-${o}.json`) && JSON.parse(read(`gas-${o}.json`))]).filter(([, v]) => v));
if (Object.keys(gas).length) {
    say('## Gas per transaction (latency run: 300 trades, 2 per epoch, 6 bidders)\n');
    say('| Transaction | Count | Mean gas | Min | Max | Cost | Outcomes |');
    say('|---|---|---|---|---|---|---|');
    for (const [k, g] of Object.entries(gas)) {
        const ev = Object.entries(g.events).map(([e, n]) => `${e} ${n}`).join(', ');
        say(`| ${k} | ${g.transactions} | ${fmt(g.gas.mean)} | ${fmt(g.gas.min)} | ${fmt(g.gas.max)} | ${usd(g.gas.mean)} | ${ev} |`);
    }
    if (gas.commit && gas.report && gas.settle && gas.rebalance && gas['swap-unprotected']) {
        const per = gas.commit.gas.mean + gas.settle.gas.mean + (gas.report.gas.mean * 6 + gas.rebalance.gas.mean) / 2;
        const sw = gas['swap-unprotected'].gas.mean;
        say(`\nPer trade under MEVRES: commit + settle + (6 reports + rebalance) / 2 trades = **${fmt(per)} gas (${usd(per)})**, `
          + `against **${fmt(sw)} gas (${usd(sw)})** for an unprotected swap: **${(per / sw).toFixed(1)}×**.`);
        say(`\nCapacity of a 30,000,000-gas block (the limit configured here): about **${fmt(30e6 / per)} MEVRES trades** `
          + `against **${fmt(30e6 / sw)} unprotected swaps**. On a real chain gas, not node CPU, sets this limit.`);
    }
    say();
}

const scaling = read('gas-scaling.json') && JSON.parse(read('gas-scaling.json'));
if (scaling) {
    say('## Gas per trade by number of bidders and trades per epoch\n');
    say(`Unprotected swap: ${fmt(scaling.swap)} gas (${usd(scaling.swap)}).\n`);
    say('| Bidders | Trades per epoch | Gas per trade | Cost | × swap |');
    say('|---|---|---|---|---|');
    scaling.rows.forEach(r => say(`| ${r.bidders} | ${r.perEpoch} | ${fmt(r.perTrade)} | ${usd(r.perTrade)} | ${r.vsSwap}× |`));
    say();
}

fs.writeFileSync(path.join(R, 'RESULTS.md'), out.join('\n'));
summary.gas = gas;
summary.scaling = scaling;
fs.writeFileSync(path.join(R, 'summary.json'), JSON.stringify(summary, null, 2));
console.log(out.join('\n'));
