/* Off-chain cost of MEVRES: latency and CPU time of the cryptography that runs outside the
   chain, using the prototype's own code (js/crypto.js, js/shamir.js).
     seal     Step 1, user: SHA-256 commitment + AES-256-GCM encryption + Shamir split of the key
     combine  Step 3, any t+1 nodes: rebuild the key from shares
     open     Step 3: AES-256-GCM decryption of the trade
     verify   Step 3: recompute the commitment and compare
   Committee sizes n = 5 ... 101 with t = (n-1)/2, so any t+1 of n nodes decrypt.
   Caveat: the prototype's threshold layer is a symmetric key split by Shamir sharing with a
   dealer. A deployed threshold public-key scheme (e.g. pairing-based) costs more per share.
   Run (Node 22+): node bench/offchain.mjs [--iters 2000] [--json results/offchain.json] */
import { writeFileSync, mkdirSync } from "node:fs";
import { dirname } from "node:path";
import { performance } from "node:perf_hooks";
import { cat, sha, seal, open } from "../js/crypto.js";
import { combine } from "../js/shamir.js";

const arg = (n, d) => { const i = process.argv.indexOf("--" + n); return i > 0 ? process.argv[i + 1] : d; };
const iters = +arg("iters", 2000);
const jsonOut = arg("json", null);
const tx = { dir: "X2Y", amountIn: "25000000000000000000", minOut: "73660050000000000000000" };
const te = new TextEncoder();

const stats = (a) => { const s = [...a].sort((x, y) => x - y); return { mean: s.reduce((p, v) => p + v, 0) / s.length, p50: s[Math.floor(s.length * 0.5)], p95: s[Math.floor(s.length * 0.95)] }; };

async function measure(fn) {
    for (let i = 0; i < 50; i++) await fn();            // warm-up
    const lat = [];
    const c0 = process.cpuUsage(), w0 = performance.now();
    for (let i = 0; i < iters; i++) { const t = performance.now(); await fn(); lat.push(performance.now() - t); }
    const wall = performance.now() - w0, c = process.cpuUsage(c0);
    return { ...stats(lat), cpuMsPerOp: (c.user + c.system) / 1000 / iters, cpuUtilPct: (c.user + c.system) / 1000 / wall * 100 };
}

const rows = [];
for (const n of [5, 11, 21, 51, 101]) {
    const t = (n - 1) / 2;
    const s = await seal(tx, n, t);
    const shares = s.shares.slice(0, t + 1);
    const key = combine(shares);
    const opened = await open(s.ct, key);
    if (!opened || JSON.stringify(opened.tx) !== JSON.stringify(tx)) throw new Error("round trip failed");
    const salt = new Uint8Array(opened.r.match(/../g).map(h => parseInt(h, 16)));
    const ops = {
        seal: () => seal(tx, n, t),
        combine: async () => combine(shares),
        open: () => open(s.ct, key),
        verify: () => sha(cat(te.encode(JSON.stringify(opened.tx)), salt)),
    };
    for (const [op, fn] of Object.entries(ops)) rows.push({ n, t, op, ...(await measure(fn)) });
}

const f = (v, d = 3) => v.toFixed(d);
console.log(`Off-chain cryptography, ${iters} iterations per cell, Node ${process.version}\n`);
console.log("| n | t+1 | Operation | Mean (ms) | p95 (ms) | CPU per op (ms) |");
console.log("|---|---|---|---|---|---|");
for (const r of rows) console.log(`| ${r.n} | ${r.t + 1} | ${r.op} | ${f(r.mean)} | ${f(r.p95)} | ${f(r.cpuMsPerOp)} |`);
if (jsonOut) { mkdirSync(dirname(jsonOut), { recursive: true }); writeFileSync(jsonOut, JSON.stringify({ iters, node: process.version, rows }, null, 2)); }
