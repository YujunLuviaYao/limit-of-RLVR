# Batch 2 summary

## 1. Agreement on shared items

label: 14/15 items unanimous, Fleiss' kappa 0.939; code_ok: 7/7 unanimous.

- b2_0133: B/A/A -> A

## 2-3. Revised grader on held-out problems (correct = A or D)

| model | stratum | responses in stratum | sampled | human: correct | A | B | C | D |
|---|---|---|---|---|---|---|---|---|
| Qwen2.5-7B | R1 | 151 | 9 | 9/9 = 100% [70, 100] | 0 | 0 | 0 | 9 |
| Qwen2.5-7B | R2 | 520 | 30 | 28/30 = 93% [79, 98] | 27 | 2 | 0 | 1 |
| Qwen2.5-7B | tool | 454 | 25 | 4/25 = 16% [6, 35] | 4 | 19 | 2 | 0 |
| Qwen2.5-7B | code_only | 2420 | 15 | 0/15 = 0% [0, 20] | 0 | 1 | 14 | 0 |
| Qwen2.5-7B | wrong_nobox | 1556 | 25 | 4/25 = 16% [6, 35] | 4 | 5 | 16 | 0 |
| Qwen2.5-7B | wrong_boxed | 9882 | 15 | 0/15 = 0% [0, 20] | 0 | 0 | 15 | 0 |
| SimpleRL-Zoo-7B | R1 | 128 | 2 | 2/2 = 100% [34, 100] | 0 | 0 | 0 | 2 |
| SimpleRL-Zoo-7B | wrong_nobox | 243 | 5 | 0/5 = 0% [0, 43] | 0 | 0 | 5 | 0 |
| SimpleRL-Zoo-7B | wrong_boxed | 8433 | 15 | 0/15 = 0% [0, 20] | 0 | 0 | 15 | 0 |

Precision of the revised grader = human-correct share in R1/R2. Missed false negatives = human-correct share in the other strata, times the stratum size.

## 4. Implied effect on pass@1 (responses on these problems)

| model | rescued by grader | of which correct (est.) | missed FN (est.) |
|---|---|---|---|
| Qwen2.5-7B | 671 | 636 (95%) | 322 |
| SimpleRL-Zoo-7B | 128 | 128 (100%) | 0 |

Divide by (number of problems x 128) for points of pass@1.

## 5. Is the executed code output a trustworthy answer? (code_ok)

| model | stratum | items with code | code_ok = Y |
|---|---|---|---|
| Qwen2.5-7B | R2 | 11 | 9/11 = 82% [52, 95] |
| Qwen2.5-7B | tool | 25 | 24/25 = 96% [80, 99] |
| Qwen2.5-7B | code_only | 15 | 15/15 = 100% [80, 100] |
| Qwen2.5-7B | wrong_nobox | 14 | 1/14 = 7% [1, 31] |
| Qwen2.5-7B | wrong_boxed | 10 | 1/10 = 10% [2, 40] |

tool: the response states no answer and its code prints the correct one (code_ok = Y means the rescue is valid). code_only: the response states a wrong answer, the code is right.

| label | items with code | code_ok = Y |
|---|---|---|
| A | 14 | 12/14 = 86% [60, 96] |
| B | 26 | 21/26 = 81% [62, 91] |
| C | 35 | 17/35 = 49% [33, 64] |

## 6. Items with code but no code_ok

none

