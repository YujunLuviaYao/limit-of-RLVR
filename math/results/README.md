# Results index (for writing the report)

All paths are relative to `math/`. Raw generations (`*.jsonl`, ~GBs) stay on HPC under
`/scratch/yy4107/rlvr/`; everything needed for the report is here.

> RQ labels below follow the final report. Script comments use the proposal numbering (code execution = RQ4, 1.5B = RQ5).

## 7B: Qwen2.5-7B vs SimpleRL-Zoo-7B, MATH500 (500 problems, n=128, qwen-boxed)

| File | What it holds | Used for |
|---|---|---|
| `results/report_tables.md` | Tables 1–4 as drafted for the report | all |
| `results/phase2_7B/rq1_summary.md` | Batch-1 annotation: A/B/C/D shares by stratum, weighted estimates, κ | RQ1 step 1 |
| `results/rq1_summary.md` | Same, with a note on the RL "A" row (single item, CI 0–25.7%) | RQ1 step 1 |
| `annotation/labels/b1_final.csv`, `b2_final.csv`, `b2_summary.md` | Final human labels, batch 1 and 2 | RQ1 step 1 |
| `annotation/GUIDELINE.md` | Labelling rules (A/B/C/D) | Method |
| `results/phase2_7B/grader_validation.md` | Revised grader vs 187 human labels (precision 0.980, recall 0.980) | Method, RQ1 |
| `results/phase2_7B/regrade_summary.md` | Responses rescued by R1/R2; pass@1 original vs revised | RQ1 step 1, RQ2 |
| `results/phase2_7B/code_summary.md` | Code execution over all responses; pass@1 tool / code_any | RQ1 step 2, RQ2 |
| `results/phase2_7B/code_on_labels.md` | Code execution on the labelled items, by label | RQ1 step 2 |
| `results/passk_{original,regraded,tool}.csv` | pass@k with paired bootstrap CIs, three conditions | RQ2, RQ3 |
| `results/phase2_7B/passk_*.txt` | Same in text form, incl. paired Base−RL differences | RQ2, RQ3 |
| `results/phase2_7B/crossover.txt` | Crossover k and k=1 / k=128 gaps per condition | RQ3 |
| `figures/fig_gap_conditions.{pdf,png}` | Base−RL gap vs k, three conditions (main figure) | RQ3 |
| `figures/fig_passk_regraded_7B.png`, `fig_passk_tool_7B.png` | pass@k curves, revised grader / + code run | RQ3 |
| `results/difficulty_summary_7B.md`, `figures/fig_difficulty_7B.pdf` | Per-level gaps, crossovers, where corrections land | RQ3 (by difficulty) |
| `results/phase2_7B/difficulty/difficulty_table.csv`, `per_problem.csv` | Data behind the difficulty analysis | RQ3 (by difficulty) |

Key numbers (from the files above):

| Condition | Base pass@1 | RL pass@1 | Gap k=1 | Gap k=128 | Crossover k |
|---|---|---|---|---|---|
| Original grader | 61.5 | 77.8 | −16.4 [−18.2, −14.5] | +2.0 [+0.4, +3.6] | ≈15.0 |
| Revised grader | 63.3 | 78.2 | −14.9 [−16.8, −13.0] | +2.0 [+0.4, +3.6] | ≈14.4 |
| Revised grader + code run | 64.6 | 78.2 | −13.6 [−15.4, −11.7] | +3.6 [+1.8, +5.4] | ≈8.6 |

## 1.5B: Qwen2.5-1.5B vs SimpleRL-Zoo-1.5B, MATH500 (500 problems, n=128, abel-simple)

Prompt: SimpleRL-Zoo trained its 0.5B/1.5B models with a simple prompt, not the Qwen chat
template (paper §2.1), so the 1.5B pair is evaluated with `abel-simple`
(`Question:\n{q}\nAnswer:\nLet's think step by step.\n`). With qwen-boxed the 1.5B base model
degenerates (repeated tokens up to the 16k limit): pass@1 ≈5% instead of ≈25%.

| File | What it holds | Used for |
|---|---|---|
| `results/phase2_1.5B/regrade_summary.md` | Responses rescued by R1/R2; pass@1 original vs revised | RQ4 |
| `results/phase2_1.5B/code_summary.md` | Code execution (base writes code in only 2.5% of responses) | RQ4 |
| `results/phase2_1.5B/passk_*.{csv,txt}` | pass@k with paired bootstrap CIs, three conditions | RQ4 |
| `results/phase2_1.5B/crossover.txt` | k=1 / k=128 gaps per condition (no crossover up to k=128) | RQ4 |
| `figures/fig_gap_conditions_1.5B.png` | Base−RL gap vs k, three conditions | RQ4 |
| `results/phase2_1.5B/difficulty/` | Per-level table and summary, per-problem CSV | RQ4 |
| `figures/fig_difficulty_1.5B.{pdf,png}` | Per-level gap figure | RQ4 |

Key numbers:

| Condition | Base pass@1 | RL pass@1 | Gap k=1 | Gap k=128 | Crossover k |
|---|---|---|---|---|---|
| Original grader | 25.1 | 57.7 | −32.6 [−35.3, −30.0] | −5.2 [−7.8, −2.6] | none (≤128) |
| Revised grader | 27.1 | 57.9 | −30.8 [−33.4, −28.2] | −5.0 [−7.6, −2.4] | none (≤128) |
| Revised grader + code run | 27.1 | 57.9 | −30.7 [−33.4, −28.2] | −4.6 [−7.2, −2.0] | none (≤128) |

Never solved in 128 samples (original grader): base 70, RL 44 problems. Only RL ever solves 36
problems, only base 10. A lenient re-check of the base responses on the 35 problems that only RL solves under the
revised grader (`check_only_rl.py`: accepts π / "pi", drops trailing units, reads "answer is"
phrases) found one formatting false negative: idx 313 (reference 12\pi), where 19 base responses
write 12π or 12pi. The other 34 are genuine base failures (201 and 431 also checked by hand).
Effect: base pass@128 +0.2 points, k=128 gap about −5.0 → −4.8; the no-crossover result stands.
