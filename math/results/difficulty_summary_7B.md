# Per-difficulty and per-problem analysis

500 problems, n = 128 samples each. Differences are Base minus RL in points of pass@k, with 95% paired bootstrap intervals over problems (2000 resamples).

## 1. Per level

### Original grader

| group | problems | Base pass@1 | RL pass@1 | Base−RL, k=1 | Base−RL, k=128 | crossover k | Base never / RL never | only Base / only RL solves |
|---|---|---|---|---|---|---|---|---|
| Level 1 | 43 | 86.2 | 93.4 | -7.2 [-11.1, -2.8] | +2.3 [+0.0, +7.0] | 2.0 | 0 / 1 | 1 / 0 |
| Level 2 | 90 | 79.3 | 91.0 | -11.6 [-15.3, -8.1] | +1.1 [+0.0, +3.3] | 5.7 | 1 / 2 | 1 / 0 |
| Level 3 | 105 | 74.3 | 89.1 | -14.8 [-18.6, -11.2] | +1.0 [+0.0, +2.9] | 29.1 | 0 / 1 | 1 / 0 |
| Level 4 | 128 | 57.7 | 76.6 | -18.9 [-22.9, -15.0] | +2.3 [+0.0, +5.5] | 15.0 | 5 / 8 | 3 / 0 |
| Level 5 | 134 | 35.0 | 56.3 | -21.3 [-25.4, -16.9] | +3.0 [-2.2, +8.2] | 18.2 | 16 / 20 | 8 / 4 |
| All | 500 | 61.5 | 77.8 | -16.4 [-18.3, -14.4] | +2.0 [+0.4, +3.8] | 15.0 | 22 / 32 | 14 / 4 |

### Revised grader

| group | problems | Base pass@1 | RL pass@1 | Base−RL, k=1 | Base−RL, k=128 | crossover k | Base never / RL never | only Base / only RL solves |
|---|---|---|---|---|---|---|---|---|
| Level 1 | 43 | 90.2 | 95.7 | -5.6 [-9.0, -1.7] | +0.0 [+0.0, +0.0] | 1.9 | 0 / 0 | 0 / 0 |
| Level 2 | 90 | 81.7 | 91.0 | -9.3 [-12.9, -5.8] | +2.2 [+0.0, +5.6] | 5.1 | 0 / 2 | 2 / 0 |
| Level 3 | 105 | 76.1 | 89.1 | -13.0 [-16.8, -9.3] | +1.0 [+0.0, +2.9] | 26.9 | 0 / 1 | 1 / 0 |
| Level 4 | 128 | 59.1 | 76.6 | -17.5 [-21.5, -13.6] | +2.3 [+0.0, +5.5] | 14.8 | 5 / 8 | 3 / 0 |
| Level 5 | 134 | 36.2 | 56.9 | -20.7 [-24.8, -16.3] | +3.0 [-2.2, +8.2] | 16.0 | 15 / 19 | 8 / 4 |
| All | 500 | 63.3 | 78.2 | -14.9 [-16.9, -13.0] | +2.0 [+0.4, +3.6] | 14.4 | 20 / 30 | 14 / 4 |

### Revised grader + code run

| group | problems | Base pass@1 | RL pass@1 | Base−RL, k=1 | Base−RL, k=128 | crossover k | Base never / RL never | only Base / only RL solves |
|---|---|---|---|---|---|---|---|---|
| Level 1 | 43 | 91.3 | 95.7 | -4.4 [-7.6, -0.9] | +0.0 [+0.0, +0.0] | 1.8 | 0 / 0 | 0 / 0 |
| Level 2 | 90 | 82.9 | 91.0 | -8.0 [-11.4, -4.7] | +2.2 [+0.0, +5.6] | 4.1 | 0 / 2 | 2 / 0 |
| Level 3 | 105 | 77.5 | 89.1 | -11.5 [-15.1, -8.1] | +1.0 [+0.0, +2.9] | 19.6 | 0 / 1 | 1 / 0 |
| Level 4 | 128 | 60.6 | 76.6 | -16.1 [-19.9, -12.2] | +3.9 [+0.8, +7.0] | 10.7 | 3 / 8 | 5 / 0 |
| Level 5 | 134 | 37.4 | 56.9 | -19.5 [-23.5, -15.2] | +7.5 [+2.2, +12.7] | 8.5 | 9 / 19 | 12 / 2 |
| All | 500 | 64.6 | 78.2 | -13.6 [-15.5, -11.7] | +3.6 [+1.8, +5.4] | 8.6 | 12 / 30 | 20 / 2 |

## 2. Where the corrections land (relative to “Original grader”)

Extra correct responses per condition, grouped by the share of the n responses the reference already credited on that problem. pass@k at large k changes only through the first row (problems the reference never credited).

### Base

| reference success on the problem | problems | Revised grader: extra correct responses (problems gaining) | Revised grader + code run: extra correct responses (problems gaining) |
|---|---|---|---|
| never (0) | 22 | 2 (2) | 40 (10) |
| rare (≤10%) | 45 | 107 (5) | 184 (22) |
| sometimes (10–50%] | 111 | 203 (37) | 407 (71) |
| usually (>50%) | 322 | 855 (172) | 1372 (240) |

| reference success | Revised grader: Δpass@1 / Δpass@128 (points, all problems) | Revised grader + code run: Δpass@1 / Δpass@128 (points, all problems) |
|---|---|---|
| never (0) | +0.0 / +0.4 | +0.1 / +2.0 |
| rare (≤10%) | +0.2 / +0.0 | +0.3 / +0.0 |
| sometimes (10–50%] | +0.3 / +0.0 | +0.6 / +0.0 |
| usually (>50%) | +1.3 / +0.0 | +2.1 / +0.0 |

### RL

| reference success on the problem | problems | Revised grader: extra correct responses (problems gaining) | Revised grader + code run: extra correct responses (problems gaining) |
|---|---|---|---|
| never (0) | 32 | 129 (2) | 129 (2) |
| rare (≤10%) | 30 | 0 (0) | 0 (0) |
| sometimes (10–50%] | 48 | 90 (1) | 90 (1) |
| usually (>50%) | 390 | 0 (0) | 0 (0) |

| reference success | Revised grader: Δpass@1 / Δpass@128 (points, all problems) | Revised grader + code run: Δpass@1 / Δpass@128 (points, all problems) |
|---|---|---|
| never (0) | +0.2 / +0.4 | +0.2 / +0.4 |
| rare (≤10%) | +0.0 / +0.0 | +0.0 / +0.0 |
| sometimes (10–50%] | +0.1 / +0.0 | +0.1 / +0.0 |
| usually (>50%) | +0.0 / +0.0 | +0.0 / +0.0 |

## 3. Problems whose status changes

- Revised grader, Base: 2 problems never solved under the reference are now solved: 467 (L2, 1/128), 481 (L5, 1/128).
- Revised grader, RL: 2 problems never solved under the reference are now solved: 456 (L1, 128/128), 481 (L5, 1/128).
- Revised grader + code run, Base: 10 problems never solved under the reference are now solved: 11 (L5, 6/128), 60 (L5, 5/128), 138 (L4, 1/128), 170 (L5, 13/128), 286 (L5, 3/128), 352 (L4, 1/128), 401 (L5, 4/128), 467 (L2, 1/128), 478 (L5, 5/128), 481 (L5, 1/128).
- Revised grader + code run, RL: 2 problems never solved under the reference are now solved: 456 (L1, 128/128), 481 (L5, 1/128).

## 4. Coverage: problems only one model ever solves (in n samples)

- Original grader: only Base 14 (94 (L5, 3/128), 129 (L5, 24/128), 156 (L3, 6/128), 189 (L5, 1/128), 214 (L5, 6/128), 245 (L4, 1/128), 264 (L5, 1/128), 303 (L5, 3/128), 332 (L4, 7/128), 372 (L2, 1/128), 381 (L5, 3/128), 445 (L4, 1/128), 456 (L1, 4/128), 497 (L5, 1/128)); only RL 4 (60 (L5, 1/128), 80 (L5, 4/128), 432 (L5, 4/128), 478 (L5, 2/128)).
- Revised grader: only Base 14 (94 (L5, 3/128), 129 (L5, 24/128), 156 (L3, 6/128), 189 (L5, 1/128), 214 (L5, 6/128), 245 (L4, 1/128), 264 (L5, 1/128), 303 (L5, 3/128), 332 (L4, 7/128), 372 (L2, 1/128), 381 (L5, 3/128), 445 (L4, 1/128), 467 (L2, 1/128), 497 (L5, 1/128)); only RL 4 (60 (L5, 1/128), 80 (L5, 4/128), 432 (L5, 4/128), 478 (L5, 2/128)).
- Revised grader + code run: only Base 20 (11 (L5, 6/128), 94 (L5, 3/128), 129 (L5, 24/128), 138 (L4, 1/128), 156 (L3, 11/128), 170 (L5, 13/128), 189 (L5, 2/128), 214 (L5, 7/128), 245 (L4, 1/128), 264 (L5, 1/128), 286 (L5, 3/128), 303 (L5, 3/128), 332 (L4, 7/128), 352 (L4, 1/128), 372 (L2, 1/128), 381 (L5, 3/128), 401 (L5, 4/128), 445 (L4, 1/128), 467 (L2, 1/128), 497 (L5, 1/128)); only RL 2 (80 (L5, 4/128), 432 (L5, 4/128)).
