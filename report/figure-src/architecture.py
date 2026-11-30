"""System block diagram of MEVRES. Run: python3 architecture.py <out_dir>"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle

BLUE, ORANGE, GREEN, PURPLE, INK, GREY = "#2a78d6", "#eb6834", "#1baf7a", "#6250d6", "#1d2333", "#8a93a3"
plt.rcParams.update({"font.family": "DejaVu Serif", "font.size": 10})
fig, ax = plt.subplots(figsize=(11, 6.6))
ax.set_xlim(0, 110); ax.set_ylim(0, 66); ax.axis("off")

def box(x, y, w, h, title, lines=(), color=BLUE, fill="#ffffff", title_size=11):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", lw=1.8, ec=color, fc=fill))
    ax.text(x + w / 2, y + h - 2.4, title, ha="center", va="top", fontsize=title_size, weight="bold", color=color)
    for i, l in enumerate(lines):
        ax.text(x + w / 2, y + h - 6.4 - i * 3.3, l, ha="center", va="top", fontsize=8.6, color=INK)

def arrow(x1, y1, x2, y2, label, color=INK, lx=None, ly=None, ha="center", rad=0.0):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", lw=1.6, color=color, mutation_scale=14, connectionstyle=f"arc3,rad={rad}"))
    if label:
        ax.text(lx if lx is not None else (x1 + x2) / 2, ly if ly is not None else (y1 + y2) / 2, label,
                ha=ha, va="center", fontsize=8.6, color=color,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none"))

def step(x, y, n, color):
    ax.add_patch(Circle((x, y), 1.7, color=color, zorder=5))
    ax.text(x, y, str(n), ha="center", va="center", color="white", fontsize=9, weight="bold", zorder=6)

# off-chain actors
box(1, 46, 25, 17, "User (wallet)", ["builds trade TX and salt r", "c = H(TX ‖ r)", "CT = Enc_pk(TX ‖ r)"], ORANGE)
box(42, 46, 26, 17, "Threshold committee", ["key shared by n nodes (DKG)", "any t+1 can decrypt"], PURPLE)
for i in range(5):
    ax.add_patch(Circle((47.5 + i * 3.8, 48.6), 1.2, ec=PURPLE, fc="#efedfb", lw=1.2))
    ax.text(47.5 + i * 3.8, 48.6, f"N{i+1}", ha="center", va="center", fontsize=6.5, color=PURPLE)
box(83, 46, 26, 17, "Arbitrageurs (m)", ["price beliefs v_i from", "external markets (CEX)", "report a price, not an amount"], GREEN)

# on-chain
ax.add_patch(FancyBboxPatch((1, 1), 108, 36, boxstyle="round,pad=0.4,rounding_size=1.5", lw=1.2, ec=GREY, fc="#f6f7f9", ls="--"))
ax.text(4, 2.4, "Blockchain: the block producer orders transactions but cannot read CT", fontsize=8.4, color=GREY, style="italic", va="center")
box(4, 5.5, 72, 26.5, "MEVRES smart contract", [], BLUE, fill="#ffffff", title_size=11.5)
subs = [("Commit\nregistry", "(c, CT, collateral)"), ("Report book", "q_i per epoch"),
        ("Verify +\n2nd-price auction", "H(TX‖r) = c ?  winner, p"), ("Bundle\ncheck", "s0→s1→s2→s0")]
for i, (t, d) in enumerate(subs):
    x = 7 + i * 17.2
    ax.add_patch(FancyBboxPatch((x, 9), 14.6, 15, boxstyle="round,pad=0.3,rounding_size=0.8", lw=1.1, ec=BLUE, fc="#e9f1fb"))
    ax.text(x + 7.3, 21.6, t, ha="center", va="top", fontsize=8.6, weight="bold", color=BLUE)
    ax.text(x + 7.3, 12.6, d, ha="center", va="center", fontsize=7.4, color=INK)
    if i < 3:
        ax.annotate("", xy=(x + 17.0, 16.5), xytext=(x + 14.8, 16.5), arrowprops=dict(arrowstyle="-|>", lw=1.1, color=BLUE, mutation_scale=10))
box(82, 20, 24, 12, "CFMM pool", ["reserves x · y = k", "ends every bundle at s0"], INK)
box(82, 4, 11, 12, "User", ["refund", "α·p"], ORANGE, title_size=9.5)
box(95, 4, 11, 12, "LPs", ["(1−α)·p", "+ LVR auction"], GREEN, title_size=9.5)

# flows
arrow(13, 46, 13, 32.3, "commit (c, CT)", ORANGE, lx=15.5, ly=40, ha="left")
step(13, 36.2, 1, ORANGE)
arrow(96, 46, 68, 32.3, "price reports q_i", GREEN, lx=84, ly=40.4)
step(89.5, 42.8, 2, GREEN)
arrow(46, 32.3, 50, 46, "", PURPLE, rad=-0.25)
arrow(58, 46, 54, 32.3, "", PURPLE, rad=-0.25)
ax.text(56.5, 40.2, "CT after the bid deadline;\nt+1 decryption shares back", ha="left", va="center", fontsize=8.2, color=PURPLE,
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none"))
step(43.2, 40, 3, PURPLE)
arrow(76.3, 24, 81.6, 26, "", BLUE)
ax.text(79, 30.6, "atomic\nbundle", ha="center", va="top", fontsize=7.6, color=BLUE)
step(79, 33.6, 4, BLUE)
arrow(76.3, 9, 81.6, 9, "", ORANGE)
arrow(76.3, 7.5, 94.6, 6.4, "", GREEN, rad=0.18)
step(79, 13.0, 5, BLUE)

fig.tight_layout(pad=0.3)
out = sys.argv[1] if len(sys.argv) > 1 else "."
fig.savefig(f"{out}/system_architecture.pdf"); fig.savefig(f"{out}/system_architecture.png", dpi=200)
print("wrote", out + "/system_architecture.{pdf,png}")
