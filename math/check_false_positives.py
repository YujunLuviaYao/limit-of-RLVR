"""False-positive check for the reference answers that the authors' strip_string corrupts.

strip_string removes "unit" words listed in parser.unit_texts, including single letters
(a, c, d, g, h, l, m, s, t), "pm" and "east". It is applied to the reference answer too, so
five MATH500 references are changed before comparison:

    96   1 \\pm \\sqrt{19}        -> 1\\\\sqrt{19}
    97   \\text{east}            -> ""            (empty reference)
    102  (a+5)(b+2)             -> (+5)(b+2)
    284  3 \\pm 2 \\sqrt{2}       -> 3\\2\\sqrt{2}
    422  \\{1\\pm\\sqrt{5},-2\\}    -> {1\\\\sqrt{5},-2}

A wrong response can then match the corrupted reference (false positive), or a right one can
miss it (false negative). For every response to these problems this script grades twice:

    original  the saved score (corrupted reference, unit words removed from the prediction)
    fixed     unit removal switched off for both the reference and the prediction
              (extract_answer with skip_unit, as the authors do for minerva_math)

and reports, per model and problem, how many responses each grading accepts and how many
change. Responses whose verdict changes are written to a CSV for a quick manual look, and
every distinct accepted answer is listed: math_equal itself can accept a wrong answer (it
treats (a+5)(b-2) and (a+5)(b+2) as equal), which only a human can spot.

Usage (math/ directory, evaluation environment active, CPU only, ~1 minute):
  python check_false_positives.py \\
      'Qwen2.5-7B=$SCRATCH/rlvr/main_out*/Qwen2.5-7B/chunk_*/math500/*.jsonl' \\
      'SimpleRL-Zoo-7B=$SCRATCH/rlvr/main_out*/SimpleRL-Zoo-7B/chunk_*/math500/*.jsonl' \\
      --out_dir $SCRATCH/rlvr/phase2/false_positives
"""
import argparse
import csv
import glob
import json
import os
import signal
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "examples", "math_eval"))

CORRUPTED = [96, 97, 102, 284, 422]


class _Timeout(Exception):
    pass


def _alarm(signum, frame):
    raise _Timeout()


def equal(pred, gt, seconds=5):
    from grader import math_equal
    old = signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(seconds)
    try:
        return bool(math_equal(pred, gt))
    except Exception:
        return False
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)


def fixed_extract(text):
    """Authors' extract_answer with unit removal switched off (their minerva_math branch)."""
    from parser import extract_answer
    try:
        return extract_answer(text, "minerva_math")
    except Exception:
        return ""


def load(pattern, wanted):
    recs = {}
    for f in sorted(glob.glob(pattern)):
        if f.endswith("_metrics.json"):
            continue
        with open(f, encoding="utf-8") as fh:
            for line in fh:
                d = json.loads(line)
                if d["idx"] in wanted:
                    recs[d["idx"]] = d
    return recs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("models", nargs="+", help="NAME=GLOB of math_eval.py output jsonl files")
    ap.add_argument("--idx", type=int, nargs="+", default=CORRUPTED)
    ap.add_argument("--out_dir", default="false_positives")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    rows, changed, accepted = [], [], []
    for spec in args.models:
        name, pattern = spec.split("=", 1)
        recs = load(pattern, set(args.idx))
        missing = sorted(set(args.idx) - set(recs))
        if missing:
            print(f"[{name}] problems not found: {missing}")
        for idx in sorted(recs):
            d = recs[idx]
            gt_fixed = fixed_extract(d["gt_cot"]) if d.get("gt_cot") else d["gt"]
            n = len(d["code"])
            orig = [bool(s) for s in d["score"]][:n]
            fixed = []
            for i, text in enumerate(d["code"]):
                p = fixed_extract(text)
                ok = equal(p, gt_fixed)
                fixed.append(ok)
                if ok != orig[i]:
                    changed.append({
                        "model": name, "idx": idx, "response": i,
                        "gt_original": d["gt"], "gt_fixed": gt_fixed,
                        "pred_original": d["pred"][i], "pred_fixed": p,
                        "original": int(orig[i]), "fixed": int(ok),
                        "kind": "possible false positive" if orig[i] else "possible false negative",
                        "response_tail": text[-400:].replace("\n", " "),
                    })
            acc = Counter(fixed_extract(t) for t, o, f in zip(d["code"], orig, fixed) if o or f)
            accepted.append((name, idx, gt_fixed, acc))
            fp = sum(o and not f for o, f in zip(orig, fixed))
            fn = sum(f and not o for o, f in zip(orig, fixed))
            rows.append((name, idx, d["gt"], gt_fixed, n, sum(orig), sum(fixed), fp, fn))
            print(f"[{name}] idx {idx}: original {sum(orig)}/{n}, fixed {sum(fixed)}/{n}, "
                  f"orig-only {fp}, fixed-only {fn}", flush=True)

    md = os.path.join(args.out_dir, "false_positives.md")
    with open(md, "w", encoding="utf-8") as f:
        f.write("# False-positive check: references corrupted by unit_texts\n\n")
        f.write("original = saved score (corrupted reference); fixed = unit removal off for "
                "reference and prediction. orig-only = accepted only with the corrupted "
                "reference (possible false positives); fixed-only = possible false negatives.\n\n")
        f.write("| model | idx | reference (corrupted) | reference (fixed) | n | original correct "
                "| fixed correct | orig-only | fixed-only |\n|---|---|---|---|---|---|---|---|---|\n")
        for r in rows:
            f.write("| {} | {} | `{}` | `{}` | {} | {} | {} | {} | {} |\n".format(*r))
        for name in dict.fromkeys(r[0] for r in rows):
            rs = [r for r in rows if r[0] == name]
            f.write(f"\n{name}: {sum(r[7] for r in rs)} possible false positives and "
                    f"{sum(r[8] for r in rs)} possible false negatives out of "
                    f"{sum(r[4] for r in rs)} responses to these problems.\n")
        f.write("\n## Distinct accepted answers (for a manual look)\n\n"
                "Every distinct answer accepted by either grading, with its count. Anything that "
                "is not the reference is a false positive of math_equal itself, which this check "
                "cannot detect automatically (e.g. math_equal treats (a+5)(b-2) and (a+5)(b+2) "
                "as equal).\n\n| model | idx | reference | accepted answers (count) |\n|---|---|---|---|\n")
        for name, idx, gt, acc in accepted:
            items = "; ".join(f"`{a}` ({c})" for a, c in acc.most_common())
            f.write(f"| {name} | {idx} | `{gt}` | {items} |\n")
    with open(os.path.join(args.out_dir, "changed_responses.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(changed[0]) if changed else ["model"])
        w.writeheader()
        w.writerows(changed)
    print(f"\nwrote {md} and changed_responses.csv ({len(changed)} responses changed)")


if __name__ == "__main__":
    main()
