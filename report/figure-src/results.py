"""Result figures for the report and slides, drawn from the measured data.

Inputs:  caliper/results/summary.json (scripts/summarize.js), caliper/results/gas-scaling.json,
         caliper/results/offchain.json (prototype/bench/offchain.mjs),
         prototype/bench/results.md numbers for the attacker sweep (copied below).
Run from report/:  python3 figure-src/results.py ../caliper/results Figures
"""
import json
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RES, OUT = sys.argv[1], sys.argv[2]
BLUE, ORANGE, GREY, GREEN, PURPLE, INK = "#2a78d6", "#eb6834", "#9aa3b0", "#1baf7a", "#6250d6", "#1d2333"
plt.rcParams.update({"font.family": "DejaVu Serif", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e3e6eb", "grid.linewidth": 0.8, "axes.axisbelow": True})
summary = json.load(open(f"{RES}/summary.json"))
scaling = json.load(open(f"{RES}/gas-scaling.json"))
off = json.load(open(f"{RES}/offchain.json"))


def save(fig, name):
    fig.tight_layout()
    fig.savefig(f"{OUT}/{name}.pdf")
    fig.savefig(f"{OUT}/{name}.png", dpi=200)
    plt.close(fig)
    print("wrote", name)


def label_bars(ax, bars, fmt="{:.1f}", size=8):
    for b in bars:
        ax.annotate(fmt.format(b.get_height()), (b.get_x() + b.get_width() / 2, b.get_height()),
                    xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=size)


# 1. attacker sweep and encryption-only ablation (prototype/bench/results.md, 1,000 runs)
rates = ["100%", "50%", "20%", "5%"]
unprot, enc, mev = [164.2, 117.3, 88.9, 74.8], [70.1] * 4, [35.9] * 4
fig, ax = plt.subplots(figsize=(7.2, 3.6))
w, xs = 0.26, range(4)
label_bars(ax, ax.bar([x - w for x in xs], unprot, w, color=ORANGE, label="Unprotected DEX"))
label_bars(ax, ax.bar(list(xs), enc, w, color=GREY, label="Encrypted only"))
label_bars(ax, ax.bar([x + w for x in xs], mev, w, color=BLUE, label="MEVRES"))
ax.set_xticks(list(xs), rates)
ax.set_xlabel("Share σ of profitable trades sandwiched on the unprotected DEX")
ax.set_ylabel("Average user cost (bps)")
ax.set_ylim(0, 185)
ax.legend(frameon=False, ncol=3, loc="upper right")
save(fig, "sim_sweep")

# 2. gas per trade: composition of one MEVRES trade against a swap (Caliper run)
g = summary["gas"]
m = lambda k: g[k]["gas"]["mean"]
parts = [("commit", m("commit"), ORANGE), ("settle", m("settle"), BLUE),
         ("reports\n(6 ÷ 2 trades)", 6 * m("report") / 2, GREEN), ("rebalance\n(÷ 2 trades)", m("rebalance") / 2, PURPLE)]
fig, ax = plt.subplots(figsize=(7.2, 2.4))
left = 0
for name, v, c in parts:
    ax.barh(1, v / 1000, left=left / 1000, color=c, height=0.55)
    ax.text((left + v / 2) / 1000, 1, f"{name}\n{v/1000:.0f}k", ha="center", va="center", fontsize=7.2, color="white")
    left += v
ax.barh(0, m("swap-unprotected") / 1000, color=GREY, height=0.55)
ax.text(m("swap-unprotected") / 1000 + 6, 0, f"{m('swap-unprotected')/1000:.0f}k", va="center", fontsize=8.5)
ax.text(left / 1000 + 6, 1, f"{left/1000:.0f}k  ({left / m('swap-unprotected'):.1f}× swap)", va="center", fontsize=8.5, weight="bold")
ax.set_yticks([0, 1], ["Unprotected\nswap", "MEVRES\ntrade"])
ax.set_xlabel("Gas per trade (thousands), 6 bidders, 2 trades per epoch")
ax.set_xlim(0, 700)
ax.grid(axis="y", visible=False)
save(fig, "gas_breakdown")

# 3. gas scaling with bidders and trades per epoch
fig, ax = plt.subplots(figsize=(7.2, 3.4))
per_epoch = [1, 2, 10, 50]
for b, c in [(2, BLUE), (6, GREEN), (12, PURPLE), (32, ORANGE)]:
    ys = [next(r["vsSwap"] for r in scaling["rows"] if r["bidders"] == b and r["perEpoch"] == p) for p in per_epoch]
    ax.plot(per_epoch, ys, marker="o", color=c, lw=2, label=f"{b} bidders")
ax.set_xscale("log")
ax.set_xticks(per_epoch, [str(p) for p in per_epoch])
ax.set_xlabel("Trades per epoch (sharing one set of reports and one rebalance)")
ax.set_ylabel("Gas per trade (× unprotected swap)")
ax.axhline(1, color=INK, lw=0.8, ls="--")
ax.text(1.05, 2.2, "unprotected swap = 1×", fontsize=8)
ax.legend(frameon=False)
save(fig, "gas_scaling")

# 4. throughput and node CPU per operation
ops = ["swap-unprotected", "commit", "report", "settle", "rebalance"]
short = ["swap\n(baseline)", "commit", "report", "settle", "rebalance"]
runs = summary["runs"]
find = lambda run, prefix, op: next(r for r in runs[run] if r["name"] == prefix + op)
tput = [find("block1s", "max-", o)["tput"] for o in ops]
cpu50 = [find("automine", "", o)["node"]["cpuAvg"] for o in ops]
cpumax = [find("block1s", "max-", o)["node"]["cpuAvg"] for o in ops]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.6, 3.4))
colors = [GREY, ORANGE, GREEN, BLUE, PURPLE]
label_bars(a1, a1.bar(short, tput, color=colors), "{:.0f}")
a1.set_title("(a) Maximum sustained throughput, 1 s blocks", fontsize=10)
a1.set_ylabel("Transactions per second")
w = 0.38
label_bars(a2, a2.bar([i - w / 2 for i in range(5)], cpu50, w, color=GREY, label="fixed 50 TPS"), "{:.0f}", 7.5)
label_bars(a2, a2.bar([i + w / 2 for i in range(5)], cpumax, w, color=BLUE, label="maximum rate"), "{:.0f}", 7.5)
a2.set_xticks(range(5), short)
a2.set_title("(b) Blockchain node CPU (average)", fontsize=10)
a2.set_ylabel("CPU % of one core")
a2.legend(frameon=False, fontsize=8.5)
for a in (a1, a2):
    a.tick_params(axis="x", labelsize=8.5)
save(fig, "caliper_perf")

# 5. latency by block time
lat = {k: [find(k, p, o)["avgLat"] for o in ops] for k, p in [("automine", ""), ("block1s", "max-"), ("block12s", "eth12-")]}
fig, ax = plt.subplots(figsize=(7.2, 3.4))
w = 0.27
for i, (k, c, lab) in enumerate([("automine", GREY, "automine (block per tx)"), ("block1s", BLUE, "1 s blocks"), ("block12s", ORANGE, "12 s blocks (Ethereum-like)")]):
    vals = [max(v, 0.005) for v in lat[k]]
    label_bars(ax, ax.bar([x + (i - 1) * w for x in range(5)], vals, w, color=c, label=lab), "{:.2f}", 7)
ax.set_yscale("log")
ax.set_ylim(0.003, 40)
ax.set_xticks(range(5), short)
ax.set_ylabel("Average latency (s, log scale)")
ax.legend(frameon=False, fontsize=8.5, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3)
save(fig, "latency_blocks")

# 6. end-to-end latency of one trade under 12 s blocks (three dependent phases)
L = dict(zip(ops, lat["block12s"]))
block = 12.0
swap_total = L["swap-unprotected"]
phases = [("commit included", L["commit"], ORANGE), ("bidding: reports in next block", block, GREEN),
          ("decrypt + settle in next block", block, BLUE)]
mev_total = sum(p[1] for p in phases)
fig, ax = plt.subplots(figsize=(8.4, 2.4))
ax.barh(1, swap_total, color=GREY, height=0.5)
ax.text(swap_total + 0.5, 1, f"{swap_total:.1f} s", va="center", fontsize=8.5)
left = 0
for name, v, c in phases:
    ax.barh(0, v, left=left, color=c, height=0.5)
    ax.text(left + v / 2, 0, name, ha="center", va="center", fontsize=7.4, color="white")
    left += v
ax.text(left + 0.5, 0, f"≈ {mev_total:.0f} s", va="center", fontsize=8.5, weight="bold")
for k in range(1, 4):
    ax.axvline(k * block, color=INK, lw=0.6, ls=":")
ax.set_yticks([0, 1], ["MEVRES trade", "Unprotected swap"])
ax.set_xlabel("Seconds from submission to settlement (12 s blocks)")
ax.set_xlim(0, 40)
ax.grid(axis="y", visible=False)
save(fig, "latency_timeline")

# 7. off-chain cryptography cost against committee size
fig, ax = plt.subplots(figsize=(7.2, 3.2))
for op, c, lab in [("seal", ORANGE, "seal: commit + encrypt + split (user)"), ("combine", PURPLE, "combine t+1 shares (nodes)"),
                   ("open", BLUE, "decrypt"), ("verify", GREEN, "verify commitment")]:
    rows = [r for r in off["rows"] if r["op"] == op]
    ax.plot([r["n"] for r in rows], [r["mean"] for r in rows], marker="o", lw=2, color=c, label=lab)
ax.set_xscale("log")
ax.set_xticks([5, 11, 21, 51, 101], ["5", "11", "21", "51", "101"])
ax.set_xlabel("Committee size n (threshold t+1 = (n+1)/2)")
ax.set_ylabel("Mean time per operation (ms)")
ax.legend(frameon=False, fontsize=8.5)
save(fig, "offchain_crypto")
