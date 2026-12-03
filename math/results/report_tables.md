# Report tables (MATH500, Qwen2.5-7B vs SimpleRL-Zoo-7B, n = 128 samples per problem)

Sources: `results/passk_*.csv` (paired bootstrap, 2000 resamples of problems),
`annotation/labels/b1_final.csv` + rq1_summary.md (batch 1, 200 problems),
`annotation/labels/b2_summary.md` (batch 2, the 300 held-out problems),
code_summary.md / regrade_summary.md (all 500 problems). Figure: `figures/fig_gap_conditions.pdf`.

## Table 1. Reproduction (original grader)

| k | Base | RL | Base − RL [95% CI] |
|---|---|---|---|
| 1 | 61.5 | 77.8 | −16.4 [−18.2, −14.5] |
| 8 | 86.8 | 88.3 | −1.5 [−2.8, −0.2] |
| 16 | 90.4 | 90.3 | +0.2 [−1.1, +1.4] |
| 128 | 95.6 | 93.6 | +2.0 [+0.4, +3.6] |

Problems never solved in 128 samples: Base 22, RL 32. Crossover k ≈ 15.

## Table 2. Why do wrongly graded responses fail? (human labels)

A = correct answer stated but not extracted; B = no final answer; C = wrong answer or
repetition; D = boxed answer equivalent to the reference but not matched.

| Model | Sample (original grader: wrong) | n | A | B | C | D |
|---|---|---|---|---|---|---|
| Base | no box (batch 1, random) | 80 | 23 (29%) | 32 (40%) | 25 (31%) | 0 |
| Base | boxed (batch 1, random) | 20 | 0 | 0 | 18 (90%) | 2 (10%) |
| Base | boxed, math-verify accepts (batch 1) | 24 | 1 | 2 | 1 | 20 (83%) |
| RL | no box (batch 1, random) | 39 | 0 | 0 | 39 (100%) | 0 |
| RL | boxed (batch 1, random) | 20 | 1 (5%) | 0 | 19 (95%) | 0 |
| RL | boxed, math-verify accepts (batch 1) | 4 | 0 | 0 | 0 | 4 (100%) |

Agreement before discussion: batch 1, 19/20 shared items (Fleiss' κ = 0.95);
batch 2, 14/15 (κ = 0.94). Code use: Base 34.8% of responses contain Python code, RL 0.1%.

## Table 3. Correcting the grader and running the code

| Condition | Base pass@1 | RL pass@1 | Base − RL, k=1 | Base − RL, k=128 | Crossover k |
|---|---|---|---|---|---|
| Original grader | 61.5 | 77.8 | −16.4 [−18.2, −14.5] | +2.0 [+0.4, +3.6] | ≈ 15 |
| Revised grader | 63.3 | 78.2 | −14.9 [−16.8, −13.0] | +2.0 [+0.4, +3.6] | ≈ 14 |
| Revised grader + code run (tool) | 64.6 | 78.2 | −13.6 [−15.4, −11.7] | +3.6 [+1.8, +5.4] | ≈ 9 |
| Code counted whenever correct (code_any, upper bound) | 70.9 | 78.2 | −7.3 | – | – |

Rescued by the revised grader (all 500 problems): Base 1,167 responses (R1 269, R2 898),
RL 219 (R1 219). Responses with an empty `\boxed{}`: Base 1.33%, RL 0.53%. Never solved:
Base 22 → 20 → 12, RL 32 → 30 → 30.

## Table 4. Validation on held-out problems (batch 2, 141 responses)

| Check | Base | RL |
|---|---|---|
| Revised grader precision (human-correct among rescued) | R1 9/9, R2 28/30; est. 95% | R1 2/2; est. 100% |
| False negatives the revised grader still misses (est. responses) | ≈ 322 (≈ 0.8 points of pass@1 on these problems) | 0 |
| Recall of the revised grader (est.) | ≈ 66% | – |
| Boxed wrong answers that are actually correct | 0/15 | 0/15 |
| Executed code output is the correct answer to the question (code_ok), tool stratum | 24/25 (96%) | – |
| Code correct while the stated answer is wrong (code_only stratum) | 15/15 code_ok; 14/15 labelled C | – |

Reading: precision is high, so the corrections do not inflate the base model; recall is
below the development-set value (0.98 on batch 1), and every missed false negative belongs
to the base model, so Table 3 understates the grader's bias against the base model.
