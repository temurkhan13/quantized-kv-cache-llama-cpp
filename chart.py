# Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.
"""Chart for the article: card memory saved, and right answers won or lost. Every figure is read from results-final.txt, none is typed in.
Usage: python chart.py kv-cache-main/out/results-final.txt chart.png"""
import re, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
T = open(sys.argv[1], encoding="utf-8").read(); main = T.split("the ways of marking side by side")[0]
NAMES = [("Qwen3 8B", "qwen3-1"), ("Gemma 4 26B", "gemma-1"), ("Qwen 3.6 35B", "qwen36-1")]; P = 32768
mem = {(m, s): int(v) for m, s, v in re.findall(rf"^(\S+) {P} (\S+) .*\| (\d+) MiB$", main, re.M)}
res = {}
for n, _ in NAMES:
    part = main.split(f"=== {n} ===")[1].split("\n===")[0]
    for s, d, lo, hi in re.findall(r"^(q8|q4)\s+all .*?\| ([+-][\d.]+) points, range ([+-][\d.]+) to ([+-][\d.]+)", part, re.M): res[n, s] = tuple(map(float, (d, lo, hi)))
assert len(res) == 6 and all((k, s) in mem for _, k in NAMES for s in ("f16", "q8", "q4"))
INK, MUT, BLUE, ORA = "#191919", "#5c5c5c", "#257de0", "#f47230"; COL = {"q8": BLUE, "q4": ORA}
plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]
W, H = 1200, 1470; fig = plt.figure(figsize=(W / 150, H / 150), dpi=150, facecolor="white")
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
t = lambda x, y, s, sz, c=INK, w="normal", ha="left": ax.text(x, y, s, fontsize=sz, color=c, fontweight=w, ha=ha, va="center")
t(50, 60, "What a smaller KV cache saves,", 23, w="bold"); t(50, 116, "and what it may cost", 23, w="bold")
t(50, 172, "llama.cpp, 3 models, compared with the default 16-bit cache", 16, MUT)
for x, s, n in ((50, "q8", "8 bits (q8_0)"), (330, "q4", "4 bits (q4_0)")): ax.add_patch(Rectangle((x, 212), 26, 26, color=COL[s], lw=0)); t(x + 38, 225, n, 15)
t(50, 292, "Total VRAM saved, with 32,768 tokens of context reserved", 16, w="bold")
X0, X1, h = 300, 830, 40; top = 330; most = max(mem[k, "f16"] - mem[k, "q4"] for _, k in NAMES)
for i, (n, k) in enumerate(NAMES):
    y = top + i * 122; t(X0 - 22, y + h + 2, n, 15, w="bold", ha="right")
    for j, s in enumerate(("q8", "q4")):
        v = mem[k, "f16"] - mem[k, s]; w = (X1 - X0) * v / most; yy = y + j * (h + 4)
        ax.add_patch(FancyBboxPatch((X0 + 4, yy + 4), w - 8, h - 8, boxstyle="round,pad=4,rounding_size=6", color=COL[s], lw=0)); ax.add_patch(Rectangle((X0, yy), min(w - 6, 12), h, color=COL[s], lw=0))
        t(X0 + w + 12, yy + h / 2, f"{v:,} MiB, {100 * v / mem[k, 'f16']:.0f}%", 14, w="bold")
ax.plot([X0] * 2, [top - 6, top + 2 * 122 + 90], color="#9a9a9a", lw=1)
t(50, 742, "Change in accuracy vs the 16-bit cache (percentage points)", 16, w="bold")
lo, hi = -7, 5; px = lambda v: X0 + (1110 - X0) * (v - lo) / (hi - lo); top = 800
ax.add_patch(Rectangle((px(lo), top - 10), px(-5) - px(lo), 380, color="#f6e9e4", lw=0, zorder=-2))
for k, s in enumerate(("5 points", "or more", "lost")): t((px(lo) + px(-5)) / 2, top + 150 + 32 * k, s, 13.5, "#7a3b22", ha="center")
for v in (-5, 0, 5): ax.plot([px(v)] * 2, [top - 10, top + 370], color="#9a9a9a" if v == 0 else "#cfcfcf", lw=1.2 if v == 0 else 1, zorder=-1); t(px(v), top + 392, f"{v:+d}" if v else "0", 15, MUT, ha="center")
for i, (n, _) in enumerate(NAMES):
    y = top + 28 + i * 122; t(X0 - 22, y + 24, n, 15, w="bold", ha="right")
    for j, s in enumerate(("q8", "q4")):
        d, a, b = res[n, s]; yy = y + j * 48
        ax.plot([px(a), px(b)], [yy, yy], color=COL[s], lw=4, solid_capstyle="round"); ax.plot(px(d), yy, "o", ms=11, color=COL[s], mec="white", mew=1.5)
for k, s in enumerate(("560 questions per setting, with about 14,000 to 31,000 tokens of text each.", "Dot: measured change. Line: likely range, 95% for all six together.", "Line clear of the shaded part: a loss of 5 points or more is ruled out.", "A smaller second test calls 4 bits \"not free\" on Gemma at one length.")): t(50, 1252 + 40 * k, s, 15, MUT)
t(50, 1430, "temhan.dev", 15, MUT)
fig.savefig(sys.argv[2], facecolor="white"); print({k: v for k, v in mem.items()}, res)
