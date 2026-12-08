# Revised grader vs human labels (A/D = correct, B/C = wrong)

items: 187   TP 50  FP 1  FN 1  TN 135
precision 0.980   recall 0.980   accuracy 0.989

| label | n | revised says correct | via R1 | via R2 |
|---|---|---|---|---|
| A | 25 | 24 | 0 | 24 |
| B | 34 | 1 | 0 | 1 |
| C | 102 | 0 | 0 | 0 |
| D | 26 | 26 | 26 | 0 |

| model | source | n | label A/D | revised correct | agree |
|---|---|---|---|---|---|
| Qwen2.5-7B | boxed_mv | 24 | 21 | 21 | 24 |
| Qwen2.5-7B | boxed_random | 20 | 2 | 2 | 20 |
| Qwen2.5-7B | no_box | 80 | 23 | 24 | 79 |
| SimpleRL-Zoo-7B | boxed_mv | 4 | 4 | 4 | 4 |
| SimpleRL-Zoo-7B | boxed_random | 20 | 1 | 0 | 19 |
| SimpleRL-Zoo-7B | no_box | 39 | 0 | 0 | 39 |

## Disagreements

| item | label | revised | rule | extracted |
|---|---|---|---|---|
| b1_0026 | A | wrong |  | `\frac{5}{8}` |
| b1_0042 | B | correct | R2 | `3! \times 4!` |
