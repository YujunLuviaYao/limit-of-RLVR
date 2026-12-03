"""Main figure: Base minus RL pass@k under the three grading conditions.

Reads the CSVs written by passk_minimal.py --csv (paired bootstrap columns diff, diff lo,
diff hi) and draws the difference in percentage points against k, with 95% intervals.

Usage (math/ directory):
    python plot_gap.py --out figures/fig_gap_conditions.png \\
        "Original grader=results/passk_original.csv" \\
        "Revised grader=results/passk_regraded.csv" \\
        "Revised grader + code run=results/passk_tool.csv"
A .pdf output is vector, for the report.
"""
import argparse
import csv

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

COLORS = ["#257de0", "#f47230", "#00b894"]   # categorical slots 1-3, fixed order
MARKERS = ["o", "s", "^"]


def read(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    k = [int(r["k"]) for r in rows]
    return k, [[100 * float(r[c]) for r in rows] for c in ("diff", "diff lo", "diff hi")]


def crossover(k, d):
    """First k (log2-interpolated) where the difference becomes >= 0."""
    import math
    for i in range(1, len(k)):
        if d[i - 1] < 0 <= d[i]:
            a, b = math.log2(k[i - 1]), math.log2(k[i])
            return 2 ** (a + (b - a) * (-d[i - 1]) / (d[i] - d[i - 1]))
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+", help="LABEL=csv")
    ap.add_argument("--out", default="figures/fig_gap_conditions.png")
    args = ap.parse_args()

    plt.rcParams.update({"font.size": 11, "axes.labelsize": 12, "legend.fontsize": 10,
                         "axes.edgecolor": "#888888", "axes.linewidth": 0.8})
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    ax.axhline(0, color="#555555", linewidth=1, zorder=1)
    for i, run in enumerate(args.runs):
        label, path = run.split("=", 1)
        k, (d, lo, hi) = read(path)
        c = COLORS[i % len(COLORS)]
        ax.fill_between(k, lo, hi, color=c, alpha=0.13, linewidth=0, zorder=2)
        ax.plot(k, d, color=c, linewidth=2, marker=MARKERS[i % 3], markersize=6,
                markeredgecolor="white", markeredgewidth=1.2, label=label, zorder=3 + i)
        x = crossover(k, d)
        print(f"{label}: crossover k ~ {x:.1f}" if x else f"{label}: no crossover",
              " | k=1 {:+.1f} [{:+.1f}, {:+.1f}]  k=128 {:+.1f} [{:+.1f}, {:+.1f}]".format(
                  d[0], lo[0], hi[0], d[-1], lo[-1], hi[-1]))
        ax.annotate(f"{d[-1]:+.1f}", (k[-1], d[-1]), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=9, color="#333333")
        ax.annotate(f"{d[0]:+.1f}", (k[0], d[0]), xytext=(-6, 0), textcoords="offset points",
                    va="center", ha="right", fontsize=9, color="#333333")
    ax.set_xscale("log", base=2)
    ax.set_xticks(k)
    ax.set_xticklabels([str(x) for x in k])
    ax.set_xlim(k[0] / 1.6, k[-1] * 1.6)
    ax.set_xlabel("k (number of samples)")
    ax.set_ylabel("pass@k, Base minus RL (points)")
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8, zorder=0)
    ax.text(0.98, 0.04, "above 0: base model better\nshaded: 95% paired bootstrap CI",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=8.5, color="#666666")
    ax.legend(loc="upper left", frameon=False)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(args.out, dpi=300 if args.out.endswith(".png") else None)
    print("saved", args.out)


if __name__ == "__main__":
    main()
