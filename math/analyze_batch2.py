"""Batch 2: independent check of the revised grader and of code execution.

Inputs (from make_batch2.py and the three annotators):
    --raw       labels_<annotator>.csv files (item_id,label,code_ok,annotator,notes)
    --key       key.csv of batch 2 (item_id -> model, source = stratum, code_result)
    --strata    strata.csv of batch 2 (population size of each model x stratum)
    --overrides optional CSV item_id,label[,code_ok] decided after discussion

What it reports (per model; Wilson 95% intervals; "correct" = label A or D):
    1. agreement on the shared items (label and code_ok), majority vote -> b2_final.csv
    2. PRECISION of the revised grader: share of R1 / R2 items that humans call correct
    3. MISSED false negatives: share of correct items in the strata the revised grader
       still calls wrong, scaled to the number of responses in each stratum
    4. implied pass@1 on these problems: original + rescued x precision + missed FN
    5. CODE: share of code_ok = Y in the tool and code_only strata (is the executed output
       a trustworthy answer?), and code_ok by label
    6. items whose response has code but code_ok was left empty (to fix before analysis)

Usage (math/ directory):
    python analyze_batch2.py --key $SCRATCH/rlvr/annotation_b2/key.csv \\
        --strata $SCRATCH/rlvr/annotation_b2/strata.csv \\
        --raw annotation/labels/b2_yujun.csv annotation/labels/b2_ganlin.csv annotation/labels/b2_haotong.csv \\
        --final annotation/labels/b2_final.csv --out annotation/labels/b2_summary.md
"""
import argparse
import csv
import math
import os
from collections import Counter, defaultdict

RESCUED = ["R1", "R2"]
STILL_WRONG = ["tool", "code_only", "wrong_nobox", "wrong_boxed"]


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def wilson(k, n, z=1.96):
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def share(k, n):
    if n == 0:
        return "-"
    lo, hi = wilson(k, n)
    return f"{k}/{n} = {100 * k / n:.0f}% [{100 * lo:.0f}, {100 * hi:.0f}]"


def fleiss(rows, cats):
    n, N = len(rows[0]), len(rows)
    P = [(sum(r.count(c) ** 2 for c in cats) - n) / (n * (n - 1)) for r in rows]
    pj = [sum(r.count(c) for r in rows) / (N * n) for c in cats]
    Pe = sum(p * p for p in pj)
    return (sum(P) / N - Pe) / (1 - Pe) if Pe < 1 else 1.0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", nargs="+", required=True)
    ap.add_argument("--key", required=True)
    ap.add_argument("--strata", required=True)
    ap.add_argument("--overrides", default=None)
    ap.add_argument("--final", default=None, help="write the merged labels here")
    ap.add_argument("--out", default=None)
    ap.add_argument("--responses_per_problem", type=int, default=128)
    args = ap.parse_args()

    raws = {os.path.basename(p): {r["item_id"]: r for r in read(p)} for p in args.raw}
    key = {r["item_id"]: r for r in read(args.key)}
    pop = {(r["model"], r["stratum"]): r for r in read(args.strata)}
    out = []

    # 1. merge + agreement
    final = {}
    for name, d in raws.items():
        for iid, r in d.items():
            final.setdefault(iid, {"labels": [], "code_ok": [], "notes": []})
            final[iid]["labels"].append(r["label"])
            final[iid]["code_ok"].append(r.get("code_ok", ""))
            if r.get("notes", "").strip():
                final[iid]["notes"].append(f"{r.get('annotator', name)}: {r['notes'].strip()}")
    shared = [i for i, v in final.items() if len(v["labels"]) == len(raws)]
    for iid, v in final.items():
        v["label"] = Counter(v["labels"]).most_common(1)[0][0]
        ok = [c for c in v["code_ok"] if c]
        v["ok"] = Counter(ok).most_common(1)[0][0] if ok else ""
        v["source"] = "single" if len(v["labels"]) == 1 else (
            "shared_unanimous" if len(set(v["labels"])) == 1 else "shared_majority")
    if args.overrides:
        for r in read(args.overrides):
            v = final[r["item_id"]]
            v["label"] = r["label"] or v["label"]
            v["ok"] = r.get("code_ok") or v["ok"]
            v["source"] = "review"
    if shared:
        rows = [final[i]["labels"] for i in shared]
        same = sum(len(set(r)) == 1 for r in rows)
        oks = [final[i]["code_ok"] for i in shared if any(final[i]["code_ok"])]
        same_ok = sum(len(set(r)) == 1 for r in oks)
        out += ["## 1. Agreement on shared items", "",
                f"label: {same}/{len(shared)} items unanimous, Fleiss' kappa {fleiss(rows, 'ABCD'):.3f}; "
                f"code_ok: {same_ok}/{len(oks)} unanimous.", ""]
        out += [f"- {i}: {'/'.join(final[i]['labels'])} -> {final[i]['label']}"
                for i in shared if len(set(final[i]['labels'])) > 1]
        out.append("")
    if args.final:
        with open(args.final, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["item_id", "label", "code_ok", "source", "raw_labels", "notes"])
            for iid in sorted(final):
                v = final[iid]
                w.writerow([iid, v["label"], v["ok"], v["source"], "/".join(v["labels"]), " | ".join(v["notes"])])

    items = []
    for iid, v in final.items():
        k = key[iid]
        items.append({"id": iid, "model": k["model"], "stratum": k["source"], "label": v["label"],
                      "ok": v["ok"], "code": k.get("code_result", "")})
    models = sorted({it["model"] for it in items})

    def sel(m, s):
        return [it for it in items if it["model"] == m and it["stratum"] == s]

    # 2-4
    out += ["## 2-3. Revised grader on held-out problems (correct = A or D)", "",
            "| model | stratum | responses in stratum | sampled | human: correct | A | B | C | D |",
            "|---|---|---|---|---|---|---|---|---|"]
    impl = {}
    for m in models:
        rescued_true = missed = rescued_all = 0.0
        for s in RESCUED + STILL_WRONG:
            rs = sel(m, s)
            size = int(pop.get((m, s), {}).get("responses_in_population", 0) or 0)
            c = Counter(r["label"] for r in rs)
            k = c["A"] + c["D"]
            if rs:
                out.append(f"| {m} | {s} | {size} | {len(rs)} | {share(k, len(rs))} | "
                           + " | ".join(str(c[L]) for L in "ABCD") + " |")
                if s in RESCUED:
                    rescued_true += size * k / len(rs)
                    rescued_all += size
                else:
                    missed += size * k / len(rs)
            elif size and s in RESCUED:
                rescued_all += size
                rescued_true += size  # unsampled rescued stratum: assume precise
        impl[m] = (rescued_all, rescued_true, missed)
    out += ["", "Precision of the revised grader = human-correct share in R1/R2. Missed false "
            "negatives = human-correct share in the other strata, times the stratum size.", ""]
    out += ["## 4. Implied effect on pass@1 (responses on these problems)", "",
            "| model | rescued by grader | of which correct (est.) | missed FN (est.) |",
            "|---|---|---|---|"]
    for m, (ra, rt, mi) in impl.items():
        out.append(f"| {m} | {ra:.0f} | {rt:.0f} ({100 * rt / ra:.0f}%) | {mi:.0f} |" if ra else
                   f"| {m} | 0 | - | {mi:.0f} |")
    out += ["", f"Divide by (number of problems x {args.responses_per_problem}) for points of pass@1.", ""]

    # 5. code
    out += ["## 5. Is the executed code output a trustworthy answer? (code_ok)", "",
            "| model | stratum | items with code | code_ok = Y |", "|---|---|---|---|"]
    for m in models:
        for s in RESCUED + STILL_WRONG:
            rs = [r for r in sel(m, s) if r["code"] not in ("", "no_code")]
            if rs:
                y = sum(r["ok"] == "Y" for r in rs)
                out.append(f"| {m} | {s} | {len(rs)} | {share(y, len(rs))} |")
    out += ["", "tool: the response states no answer and its code prints the correct one (code_ok = Y "
            "means the rescue is valid). code_only: the response states a wrong answer, the code is "
            "right.", "", "| label | items with code | code_ok = Y |", "|---|---|---|"]
    for L in "ABCD":
        rs = [r for r in items if r["label"] == L and r["code"] not in ("", "no_code")]
        if rs:
            out.append(f"| {L} | {len(rs)} | {share(sum(r['ok'] == 'Y' for r in rs), len(rs))} |")
    out.append("")

    # 6. missing code_ok
    miss = [r["id"] for r in items if r["code"] not in ("", "no_code") and not r["ok"]]
    out += ["## 6. Items with code but no code_ok", "", ", ".join(sorted(miss)) or "none", ""]

    txt = "\n".join(out)
    print(txt)
    if args.out:
        with open(args.out, "w") as f:
            f.write("# Batch 2 summary\n\n" + txt + "\n")
        print(f"Saved to {args.out}")


if __name__ == "__main__":
    main()
