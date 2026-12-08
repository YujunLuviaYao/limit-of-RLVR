"""Lenient recheck of base responses on the problems that only the RL model ever solves.

For the 1.5B pair, 35 problems have base = 0/128 and RL > 0 under the revised grader
(results/phase2_1.5B/difficulty/per_problem.csv). A manual look at idx 313 (reference 12\\pi)
showed base responses ending "the answer is 12π inches per second" or "12pi", which neither
grader accepts, so some of these "RL-only" problems may be formatting artifacts.

This script re-reads every base response on those problems and tries several answer
candidates, more leniently than regrade.py:

    box      last non-empty \\boxed{...}
    pred     the authors' saved prediction
    stated   regrade.stated_answer (conclusion sentence)
    phrase   text after "answer is" / "answer:" in the last 3 such phrases
    trail    the final $...$ math segment of the response

Each candidate is cleaned (unicode pi and a bare "pi" -> \\pi, trailing unit words and
degree signs dropped, $ stripped) and compared with regrade.judge. Truncated / repetitive
responses are skipped as in regrade.py. A response counts as a lenient hit if any candidate
matches. Hits are NOT automatically correct: read the listed answers and snippets.

Usage (math/ directory, evaluation environment active, CPU only, a few minutes):
  python check_only_rl.py '$SCRATCH/rlvr/scale_out_simple*/Qwen2.5-1.5B/chunk_*/math500/*.jsonl' \\
      --out_dir $SCRATCH/rlvr/phase2_1.5B_simple_500/only_rl_check
"""
import argparse
import csv
import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "examples", "math_eval"))
sys.path.insert(0, HERE)

import regrade  # noqa: E402

UNIT_TAIL = re.compile(
    r"^(.*?[\d}\)\]a-zA-Z\\]+?)\s*(\\,|\\ |~)?\s*(\\text\{[^}]*\}|\\mbox\{[^}]*\}|"
    r"(?:[a-zA-Z]+\.?\s*){1,5})$")


def clean(a):
    if a is None:
        return []
    a = a.strip().strip("$").strip().rstrip(".,;").strip()
    a = regrade.strip_math(a)
    if not a:
        return []
    out = [a]
    b = a.replace("π", "\\pi ")
    b = re.sub(r"(?<![\\a-zA-Z])pi\b", "\\\\pi ", b)
    b = re.sub(r"\^\s*\{?\\circ\}?|°|\\degree", "", b)
    b = b.replace("\\%", "").replace("%", "")
    out.append(b.strip())
    m = UNIT_TAIL.match(b.strip())  # "12\pi inches per second" -> "12\pi"
    if m and re.search(r"[\d\\]", m.group(1)):
        out.append(m.group(1).strip())
    return list(dict.fromkeys(x for x in out if x))


def candidates(text, pred):
    c = []
    boxes = [b for b in regrade.boxes(text) if b.strip()]
    if boxes:
        c.append(("box", boxes[-1]))
    if pred:
        c.append(("pred", pred))
    s = regrade.stated_answer(text)
    if s:
        c.append(("stated", s))
    for m in list(re.finditer(r"answer\s*(?:is|:)\s*:?\s*([^\n]{1,80}?)(?:\.\s|\.$|\n|$)",
                              text, re.I))[-3:]:
        c.append(("phrase", m.group(1)))
    maths = list(regrade.MATH_RE.finditer(text))
    if maths:
        c.append(("trail", maths[-1].group(0)))
    return c


def check(text, pred, gt):
    for src, a in candidates(text, pred):
        for x in clean(a):
            try:
                if regrade.judge(x, gt):
                    return src, x
            except Exception:
                pass
    return None


def _job(args):
    text, pred, gt = args
    return check(text, pred, gt)


def load(pattern):
    probs = {}
    for f in sorted(glob.glob(os.path.expandvars(pattern))):
        with open(f, encoding="utf-8") as fh:
            for line in fh:
                d = json.loads(line)
                probs[d["idx"]] = d
    return probs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base_glob")
    ap.add_argument("--per_problem", default=os.path.join(
        HERE, "results/phase2_1.5B/difficulty/per_problem.csv"))
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--snippet", type=int, default=300)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=30,
                    help="seconds per response; sympy can hang in C code, so stuck workers are killed")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    rows = list(csv.DictReader(open(args.per_problem)))
    only_rl = {int(r["idx"]): int(r["Revised grader | RL"]) for r in rows
               if int(r["Revised grader | Base"]) == 0 and int(r["Revised grader | RL"]) > 0}
    probs = load(args.base_glob)
    missing = [i for i in only_rl if i not in probs]
    print(f"{len(only_rl)} RL-only problems, {len(missing)} missing from the base files {missing}")

    # one job per base response; each runs in a worker process that is killed after --timeout
    jobs, owner = [], []
    for idx in sorted(only_rl):
        if idx not in probs:
            continue
        d = probs[idx]
        frs = d.get("finish_reason") or [None] * len(d["code"])
        preds = d.get("pred") or [None] * len(d["code"])
        for k, (t, p, fr) in enumerate(zip(d["code"], preds, frs)):
            if fr == "length" or regrade.repetitive(t):
                continue
            jobs.append((t, p, d["gt"]))
            owner.append((idx, k))
    print(f"{len(jobs)} base responses to check (truncated / repetitive ones skipped)")
    res = regrade.progress_map(_job, jobs, args.workers, every=500,
                               task_timeout=args.timeout, on_timeout=None)
    by_idx = defaultdict(list)
    for (idx, k), r in zip(owner, res):
        if r:
            by_idx[idx].append((k, r))

    summary, examples = [], []
    for idx in sorted(only_rl):
        if idx not in probs:
            continue
        d = probs[idx]
        gt = d["gt"]
        preds = d.get("pred") or [None] * len(d["code"])
        hits = by_idx[idx]
        srcs = Counter(r[0] for _, r in hits)
        answers = Counter(r[1] for _, r in hits)
        top_pred = Counter(str(p) for p in preds).most_common(3)
        summary.append((idx, gt, only_rl[idx], len(hits), dict(srcs), answers.most_common(5), top_pred))
        if hits:
            k = hits[0][0]
            examples.append((idx, gt, k, d["code"][k][-args.snippet:]))
        print(f"idx {idx:>3}  gt {gt!r:<30} RL {only_rl[idx]:>3}/128  base lenient hits {len(hits):>3}")

    md = os.path.join(args.out_dir, "only_rl_check.md")
    with open(md, "w", encoding="utf-8") as f:
        f.write("# Lenient recheck of base responses on RL-only problems (1.5B)\n\n")
        f.write("Hits are candidates for a grader false negative; confirm each by reading the snippet.\n\n")
        f.write("| idx | reference | RL correct | base lenient hits | via | accepted answers | top base preds |\n")
        f.write("|---|---|---|---|---|---|---|\n")
        for idx, gt, rl, h, s, a, tp in summary:
            f.write(f"| {idx} | `{gt}` | {rl} | {h} | {s or ''} | {a or ''} | {tp} |\n")
        n_hit = sum(1 for x in summary if x[3] > 0)
        f.write(f"\n{n_hit} of {len(summary)} problems have at least one lenient base hit.\n")
        f.write("\n## First hit per problem (end of response)\n")
        for idx, gt, k, snip in examples:
            f.write(f"\n### idx {idx} (reference `{gt}`, response {k})\n\n```\n{snip}\n```\n")
    print(f"\n{n_hit} of {len(summary)} problems have >=1 lenient base hit")
    print("wrote", md)


if __name__ == "__main__":
    main()
