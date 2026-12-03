"""Per-difficulty and per-problem analysis of Base vs RL under several grading conditions.

Each condition gives the Base and the RL result files (math_eval.py output, or the re-graded /
code-run files, which keep the same format: one line per problem, `score` = list of n bools).
The first condition is the reference (normally the original grader).

Usage (math/ directory):
    python analyze_difficulty.py --out_dir $P2_OUT/difficulty \\
        "Original grader=$SCRATCH/rlvr/main_out*/Qwen2.5-7B/chunk_*/math500/*.jsonl::$SCRATCH/rlvr/main_out*/SimpleRL-Zoo-7B/chunk_*/math500/*.jsonl" \\
        "Revised grader=$P2_OUT/regraded/Qwen2.5-7B/math500/*.jsonl::$P2_OUT/regraded/SimpleRL-Zoo-7B/math500/*.jsonl" \\
        "Revised grader + code run=$P2_OUT/code_exec/tool/Qwen2.5-7B/math500/*.jsonl::$P2_OUT/code_exec/tool/SimpleRL-Zoo-7B/math500/*.jsonl"
    (each condition is LABEL=BASE_GLOB::RL_GLOB; quote it)

Writes to --out_dir:
    difficulty_summary.md   the tables below, for the report
    difficulty_table.csv    per condition x level: pass@1, Base-RL at k=1 and k=max with paired
                            bootstrap CIs, crossover k, problems only one model ever solves
    per_problem.csv         per problem: level, #correct of Base and RL under each condition
    fig_difficulty.png/.pdf Base minus RL vs k, one panel per level

Sections of the summary:
    1. Per level: Base/RL pass@1, Base-RL at k=1 and at the largest k, crossover k.
    2. Where the corrections land: extra correct Base responses (vs the reference) split by how
       often the reference grader already credited that problem. Extra correct responses on
       problems already solved most of the time raise pass@1 but hardly change pass@k at large
       k, which is why the crossover moves only when previously unsolved problems get solved.
    3. Problems whose status changes: never solved by Base under the reference, solved under a
       later condition (and the same for RL).
    4. Coverage: problems solved (at least once in n) by only one of the two models.
"""
import argparse
import csv
import glob
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "examples/math_eval/data/math500/test.jsonl")
KS_ALL = (1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024)
COLORS = ["#257de0", "#f47230", "#00b894"]   # same order as plot_gap.py
MARKERS = ["o", "s", "^"]
BINS = [("never (0)", 0, 0), ("rare (≤10%)", 1e-9, 0.10), ("sometimes (10–50%]", 0.10 + 1e-9, 0.50),
        ("usually (>50%)", 0.50 + 1e-9, 1.0)]


def pass_at_k(n, c, k):
    if n - c < k:
        return 1.0
    return 1.0 - float(np.prod(1.0 - k / np.arange(n - c + 1, n + 1)))


def load(pattern):
    paths = sorted(glob.glob(os.path.expandvars(pattern)))
    if not paths:
        raise SystemExit(f"No files match {pattern}")
    out = {}
    for p in paths:
        with open(p) as f:
            for line in f:
                if line.strip():
                    d = json.loads(line)
                    out[d["idx"]] = ([bool(x) for x in d["score"]], d.get("level"))
    return out


def crossover(ks, d):
    """k (log2-interpolated) where Base-RL first turns >= 0; '≤1' / '>kmax' at the ends."""
    if d[0] >= 0:
        return "≤1"
    for i in range(1, len(ks)):
        if d[i - 1] < 0 <= d[i]:
            a, b = math.log2(ks[i - 1]), math.log2(ks[i])
            return f"{2 ** (a + (b - a) * (-d[i - 1]) / (d[i] - d[i - 1])):.1f}"
    return f">{ks[-1]}"


def pts(x):
    return f"{100 * x:+.1f}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("conditions", nargs="+", help="LABEL=BASE_GLOB::RL_GLOB")
    ap.add_argument("--out_dir", default="difficulty_out")
    ap.add_argument("--bootstrap", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--merge_levels", action="store_true",
                    help="merge levels 1 and 2 (small subsets have few level-1 problems)")
    ap.add_argument("--title", default=None, help="figure title, e.g. the model pair")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    src_level = {}
    if os.path.exists(SRC):
        with open(SRC) as f:
            src_level = {i: json.loads(line)["level"] for i, line in enumerate(f)}

    conds = []  # (label, base {idx: scores}, rl {idx: scores})
    levels = {}
    for c in args.conditions:
        label, rest = c.split("=", 1)
        bg, rg = rest.split("::", 1)
        b, r = load(bg), load(rg)
        conds.append((label, {i: s for i, (s, _) in b.items()}, {i: s for i, (s, _) in r.items()}))
        for d in (b, r):
            for i, (_, lv) in d.items():
                levels.setdefault(i, lv if lv is not None else src_level.get(i))
    idxs = sorted(set.intersection(*[set(b) & set(r) for _, b, r in conds]))
    if not idxs:
        raise SystemExit("The conditions share no problems")
    for label, b, r in conds:
        dropped = (set(b) | set(r)) - set(idxs)
        if dropped:
            print(f"[{label}] {len(dropped)} problems not in every condition are left out")
    n = min(len(s[i]) for _, b, r in conds for s in (b, r) for i in idxs)
    ks = [k for k in KS_ALL if k <= n]
    lv = {i: levels[i] for i in idxs}
    if args.merge_levels:
        lv = {i: (2 if l in (1, 2) else l) for i, l in lv.items()}
    groups = [(f"Level {l}" if not (args.merge_levels and l == 2) else "Level 1–2",
               [i for i in idxs if lv[i] == l]) for l in sorted(set(lv.values()))]
    groups.append(("All", idxs))
    print(f"{len(idxs)} problems, n = {n}, k up to {ks[-1]}")

    # correct counts and per-problem pass@k matrices
    cnt = [({i: sum(b[i][:n]) for i in idxs}, {i: sum(r[i][:n]) for i in idxs}) for _, b, r in conds]
    pk = {}
    for ci, (cb, cr) in enumerate(cnt):
        pk[ci] = tuple(np.array([[pass_at_k(n, c[i], k) for k in ks] for i in idxs]) for c in (cb, cr))
    pos = {i: j for j, i in enumerate(idxs)}
    rng = np.random.default_rng(args.seed)

    rows, curves = [], {}
    for gname, gi in groups:
        sel = np.array([pos[i] for i in gi])
        boot = rng.integers(0, len(sel), size=(args.bootstrap, len(sel))) if args.bootstrap else None
        for ci, (label, _, _) in enumerate(conds):
            B, R = pk[ci][0][sel], pk[ci][1][sel]
            d = B.mean(0) - R.mean(0)
            if boot is not None:
                db = (B[boot].mean(1) - R[boot].mean(1))
                lo, hi = np.percentile(db, 2.5, axis=0), np.percentile(db, 97.5, axis=0)
            else:
                lo = hi = d
            curves[(gname, ci)] = (d, lo, hi)
            cb, cr = cnt[ci]
            rows.append({
                "condition": label, "group": gname, "problems": len(gi),
                "base_pass1": B[:, 0].mean(), "rl_pass1": R[:, 0].mean(),
                "diff_k1": d[0], "diff_k1_lo": lo[0], "diff_k1_hi": hi[0],
                "diff_kmax": d[-1], "diff_kmax_lo": lo[-1], "diff_kmax_hi": hi[-1],
                "crossover_k": crossover(ks, d),
                "base_never": sum(cb[i] == 0 for i in gi), "rl_never": sum(cr[i] == 0 for i in gi),
                "base_only": sum(cb[i] > 0 and cr[i] == 0 for i in gi),
                "rl_only": sum(cr[i] > 0 and cb[i] == 0 for i in gi),
            })

    with open(os.path.join(args.out_dir, "difficulty_table.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(float(v), 4) if isinstance(v, (float, np.floating)) else v) for k, v in r.items()})
    with open(os.path.join(args.out_dir, "per_problem.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["idx", "level"] + [f"{lab} | {m}" for lab, _, _ in conds for m in ("Base", "RL")])
        for i in idxs:
            w.writerow([i, levels[i]] + [c[i] for cb, cr in cnt for c in (cb, cr)])

    # ---- summary
    km = ks[-1]
    out = [f"# Per-difficulty and per-problem analysis", "",
           f"{len(idxs)} problems, n = {n} samples each. Differences are Base minus RL in points of "
           f"pass@k, with 95% paired bootstrap intervals over problems ({args.bootstrap} resamples).", "",
           "## 1. Per level", ""]
    for ci, (label, _, _) in enumerate(conds):
        out += [f"### {label}", "",
                f"| group | problems | Base pass@1 | RL pass@1 | Base−RL, k=1 | Base−RL, k={km} | crossover k "
                f"| Base never / RL never | only Base / only RL solves |",
                "|---|---|---|---|---|---|---|---|---|"]
        for r in rows:
            if r["condition"] != label:
                continue
            out.append(f"| {r['group']} | {r['problems']} | {100 * r['base_pass1']:.1f} | {100 * r['rl_pass1']:.1f} "
                       f"| {pts(r['diff_k1'])} [{pts(r['diff_k1_lo'])}, {pts(r['diff_k1_hi'])}] "
                       f"| {pts(r['diff_kmax'])} [{pts(r['diff_kmax_lo'])}, {pts(r['diff_kmax_hi'])}] "
                       f"| {r['crossover_k']} | {r['base_never']} / {r['rl_never']} | {r['base_only']} / {r['rl_only']} |")
        out.append("")

    ref_b, ref_r = cnt[0]
    if len(conds) > 1:
        out += [f"## 2. Where the corrections land (relative to “{conds[0][0]}”)", "",
                "Extra correct responses per condition, grouped by the share of the n responses the "
                "reference already credited on that problem. pass@k at large k changes only through "
                "the first row (problems the reference never credited).", ""]
        for m, ref in (("Base", ref_b), ("RL", ref_r)):
            out += [f"### {m}", "", "| reference success on the problem | problems | "
                    + " | ".join(f"{lab}: extra correct responses (problems gaining)" for lab, _, _ in conds[1:]) + " |",
                    "|---|---|" + "---|" * (len(conds) - 1)]
            for bname, lo_, hi_ in BINS:
                gi = [i for i in idxs if lo_ <= ref[i] / n <= hi_]
                cells = []
                for ci in range(1, len(conds)):
                    cur = cnt[ci][0 if m == "Base" else 1]
                    extra = sum(cur[i] - ref[i] for i in gi)
                    gain = sum(cur[i] > ref[i] for i in gi)
                    cells.append(f"{extra} ({gain})")
                out.append(f"| {bname} | {len(gi)} | " + " | ".join(cells) + " |")
            out.append("")
            # change of pass@1 and pass@kmax vs the reference, split the same way
            out += ["| reference success | " + " | ".join(
                f"{lab}: Δpass@1 / Δpass@{km} (points, all problems)" for lab, _, _ in conds[1:]) + " |",
                    "|---|" + "---|" * (len(conds) - 1)]
            for bname, lo_, hi_ in BINS:
                gi = [i for i in idxs if lo_ <= ref[i] / n <= hi_]
                cells = []
                for ci in range(1, len(conds)):
                    j = 0 if m == "Base" else 1
                    d1 = sum(pk[ci][j][pos[i], 0] - pk[0][j][pos[i], 0] for i in gi) / len(idxs)
                    dk = sum(pk[ci][j][pos[i], -1] - pk[0][j][pos[i], -1] for i in gi) / len(idxs)
                    cells.append(f"{pts(d1)} / {pts(dk)}")
                out.append(f"| {bname} | " + " | ".join(cells) + " |")
            out.append("")

        out += ["## 3. Problems whose status changes", ""]
        for ci in range(1, len(conds)):
            for m, j in (("Base", 0), ("RL", 1)):
                newly = [i for i in idxs if cnt[0][j][i] == 0 and cnt[ci][j][i] > 0]
                lost = [i for i in idxs if cnt[0][j][i] > 0 and cnt[ci][j][i] == 0]
                desc = ", ".join(f"{i} (L{levels[i]}, {cnt[ci][j][i]}/{n})" for i in newly) or "none"
                out.append(f"- {conds[ci][0]}, {m}: {len(newly)} problems never solved under the reference are "
                           f"now solved: {desc}." + (f" Lost: {lost}." if lost else ""))
        out.append("")

    out += ["## 4. Coverage: problems only one model ever solves (in n samples)", ""]
    for ci, (label, _, _) in enumerate(conds):
        cb, cr = cnt[ci]
        ob = [i for i in idxs if cb[i] > 0 and cr[i] == 0]
        orl = [i for i in idxs if cr[i] > 0 and cb[i] == 0]
        out.append(f"- {label}: only Base {len(ob)} "
                   f"({', '.join(f'{i} (L{levels[i]}, {cb[i]}/{n})' for i in ob) or '-'}); "
                   f"only RL {len(orl)} ({', '.join(f'{i} (L{levels[i]}, {cr[i]}/{n})' for i in orl) or '-'}).")
    out.append("")
    txt = "\n".join(out)
    with open(os.path.join(args.out_dir, "difficulty_summary.md"), "w") as f:
        f.write(txt)
    print(txt)

    # ---- figure: one panel per level (not "All")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed; no figure")
        return
    lg = [g for g, _ in groups if g != "All"]
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#888888", "axes.linewidth": 0.8})
    fig, axes = plt.subplots(1, len(lg), figsize=(2.6 * len(lg), 3.3), sharey=True)
    axes = np.atleast_1d(axes)
    for ax, g in zip(axes, lg):
        ax.axhline(0, color="#555555", linewidth=1, zorder=1)
        for ci, (label, _, _) in enumerate(conds):
            d, lo, hi = (100 * x for x in curves[(g, ci)])
            c = COLORS[ci % len(COLORS)]
            ax.fill_between(ks, lo, hi, color=c, alpha=0.12, linewidth=0, zorder=2)
            ax.plot(ks, d, color=c, linewidth=2, marker=MARKERS[ci % 3], markersize=4.5,
                    markeredgecolor="white", markeredgewidth=0.8, label=label, zorder=3 + ci)
        nprob = next(len(gi) for gn, gi in groups if gn == g)
        ax.set_title(f"{g} ({nprob} problems)", fontsize=10)
        ax.set_xscale("log", base=2)
        ax.set_xticks([k for k in ks if k in (1, 4, 16, 64, 128) or k == ks[-1]])
        ax.set_xticklabels([str(k) for k in ks if k in (1, 4, 16, 64, 128) or k == ks[-1]])
        ax.grid(axis="y", color="#e6e6e6", linewidth=0.8, zorder=0)
        ax.set_xlabel("k")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axes[0].set_ylabel("pass@k, Base minus RL (points)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=len(conds), frameon=False, fontsize=9,
               bbox_to_anchor=(0.5, 1.0))
    if args.title:
        fig.text(0.5, 0.01, args.title, ha="center", va="bottom", fontsize=9, color="#666666")
    fig.tight_layout(rect=(0, 0.06 if args.title else 0, 1, 0.92))
    for ext in ("png", "pdf"):
        p = os.path.join(args.out_dir, f"fig_difficulty.{ext}")
        fig.savefig(p, dpi=300 if ext == "png" else None)
        print("saved", p)


if __name__ == "__main__":
    main()
