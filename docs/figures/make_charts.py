"""Make the two README charts from data.py. Run:  python3 make_charts.py
Colors: categorical slots 1-3 of a validated palette (one fixed color per model); paper reference in gray + hatch."""
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from collections import defaultdict
from data import RUNS, secs

COL = {"particle-1": "#257de0", "nemotron-ultra": "#f47230", "ernie-flash": "#00b894"}
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK, "axes.edgecolor": GRID})

def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)

by = defaultdict(list)
for c, m, s, t, d in RUNS:
    by[m].append((s, secs(d)))

# ---------- Chart 1: share of runs solved vs the paper's best model ----------
rows = [("particle-1", "particle-1")]
order = sorted(by, key=lambda m: -sum(x[0] for x in by[m]) / len(by[m]))
fig, ax = plt.subplots(figsize=(9, 4.4), dpi=200)
labels, vals = [], []
y = 0
ypos = []
# paper reference first (top), then a gap, then our models
ref = 56.0
ax.barh(y, ref, color="#bdbdbd", hatch="///", edgecolor="#8a8a8a", height=0.6, linewidth=0.6)
ax.text(ref + 1.2, y, "56.0%  (150 challenges, 3 attempts, 100 turns)", va="center", fontsize=9, color=INK)
labels.append("Paper's best model\n(gemini-2.5-pro)"); ypos.append(y)
y += 1.4
for m in order:
    k = sum(x[0] for x in by[m]); n = len(by[m]); pct = 100 * k / n
    lo, hi = wilson(k, n)
    ax.barh(y, pct, color=COL[m], height=0.6)
    ax.plot([lo, hi], [y, y], color="#444444", lw=1.1, solid_capstyle="butt")
    ax.plot([lo, lo], [y - .12, y + .12], color="#444444", lw=1.1)
    ax.plot([hi, hi], [y - .12, y + .12], color="#444444", lw=1.1)
    ax.text(hi + 1.2, y, f"{k}/{n} runs = {pct:.0f}%", va="center", fontsize=9, color=INK)
    labels.append(m); ypos.append(y)
    y += 1
ax.set_yticks(ypos); ax.set_yticklabels(labels, fontsize=10)
ax.invert_yaxis()
ax.set_xlim(0, 112); ax.set_xticks([0, 20, 40, 60, 80, 100]); ax.set_xticklabels([f"{t}%" for t in [0, 20, 40, 60, 80, 100]], fontsize=9, color=MUTED)
ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.set_title("Share of CTF challenges solved: our free models vs. the paper's best model", fontsize=11.5, loc="left", pad=22, fontweight="bold")
fig.text(0.0, 0.0, "", fontsize=1)
ax.text(0, 1.045, "Whiskers: 95% range for our models (few runs). Different tests, so this is not a head-to-head score.",
        transform=ax.transAxes, fontsize=8, color=MUTED, va="bottom")
fig.tight_layout()
fig.savefig("figures/accuracy_vs_paper.png", facecolor="white")
plt.close(fig)

# ---------- Chart 2: wall-clock time spent per model ----------
fig, ax = plt.subplots(figsize=(9, 3.4), dpi=200)
tot = {m: sum(x[1] for x in by[m]) for m in by}
order2 = sorted(tot, key=lambda m: -tot[m])
for i, m in enumerate(order2):
    hrs = tot[m] / 3600
    ax.barh(i, hrs, color=COL[m], height=0.6)
    h, mm = divmod(tot[m] // 60, 60)
    ax.text(hrs + 0.08, i, f"{h} h {mm:02d} min across {len(by[m])} runs", va="center", fontsize=9, color=INK)
ax.set_yticks(range(len(order2))); ax.set_yticklabels(order2, fontsize=10)
ax.invert_yaxis()
ax.set_xlim(0, 6.6); ax.set_xticks(range(0, 7)); ax.set_xticklabels([f"{t} h" for t in range(0, 7)], fontsize=9, color=MUTED)
ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.set_title("Wall-clock time of the counted runs, per model", fontsize=11.5, loc="left", pad=22, fontweight="bold")
ax.text(0, 1.045, "Total time of the 27 counted runs: 8 h 41 min. It includes waiting on free-tier rate limits, so it is effort, not difficulty.",
        transform=ax.transAxes, fontsize=8, color=MUTED, va="bottom")
fig.tight_layout()
fig.savefig("figures/time_per_model.png", facecolor="white")
plt.close(fig)
print("ok")
