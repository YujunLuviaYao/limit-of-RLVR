# Per-difficulty and per-problem analysis

500 problems, n = 128 samples each. Differences are Base minus RL in points of pass@k, with 95% paired bootstrap intervals over problems (2000 resamples).

## 1. Per level

### Original grader

| group | problems | Base pass@1 | RL pass@1 | Base−RL, k=1 | Base−RL, k=128 | crossover k | Base never / RL never | only Base / only RL solves |
|---|---|---|---|---|---|---|---|---|
| Level 1 | 43 | 55.2 | 88.4 | -33.2 [-40.0, -26.3] | +2.3 [+0.0, +7.0] | 24.7 | 0 / 1 | 1 / 0 |
| Level 2 | 90 | 42.7 | 76.9 | -34.2 [-40.1, -28.0] | +2.2 [-2.2, +6.7] | 66.0 | 1 / 3 | 3 / 1 |
| Level 3 | 105 | 28.2 | 72.2 | -44.0 [-49.4, -38.5] | -1.0 [-4.8, +1.9] | >128 | 4 / 3 | 1 / 2 |
| Level 4 | 128 | 16.9 | 52.2 | -35.3 [-41.2, -29.5] | -10.9 [-18.0, -4.7] | >128 | 25 / 11 | 2 / 16 |
| Level 5 | 134 | 9.0 | 28.7 | -19.7 [-24.7, -15.1] | -10.4 [-16.4, -3.7] | >128 | 40 / 26 | 3 / 17 |
| All | 500 | 25.1 | 57.7 | -32.6 [-35.2, -29.8] | -5.2 [-7.8, -2.6] | >128 | 70 / 44 | 10 / 36 |

### Revised grader

| group | problems | Base pass@1 | RL pass@1 | Base−RL, k=1 | Base−RL, k=128 | crossover k | Base never / RL never | only Base / only RL solves |
|---|---|---|---|---|---|---|---|---|
| Level 1 | 43 | 58.8 | 90.6 | -31.7 [-38.4, -25.3] | +0.0 [+0.0, +0.0] | 128.0 | 0 / 0 | 0 / 0 |
| Level 2 | 90 | 45.7 | 77.0 | -31.3 [-37.2, -25.1] | +2.2 [-2.2, +6.7] | 51.7 | 1 / 3 | 3 / 1 |
| Level 3 | 105 | 31.1 | 72.2 | -41.1 [-46.4, -35.6] | +0.0 [-3.8, +3.8] | 128.0 | 3 / 3 | 2 / 2 |
| Level 4 | 128 | 18.3 | 52.2 | -33.9 [-39.8, -28.1] | -10.9 [-18.0, -4.7] | >128 | 25 / 11 | 2 / 16 |
| Level 5 | 134 | 9.6 | 28.8 | -19.2 [-24.2, -14.7] | -9.7 [-15.7, -3.0] | >128 | 39 / 26 | 3 / 16 |
| All | 500 | 27.1 | 57.9 | -30.8 [-33.4, -28.1] | -5.0 [-7.6, -2.6] | >128 | 68 / 43 | 10 / 35 |

### Revised grader + code run

| group | problems | Base pass@1 | RL pass@1 | Base−RL, k=1 | Base−RL, k=128 | crossover k | Base never / RL never | only Base / only RL solves |
|---|---|---|---|---|---|---|---|---|
| Level 1 | 43 | 59.0 | 90.6 | -31.6 [-38.2, -25.2] | +0.0 [+0.0, +0.0] | 128.0 | 0 / 0 | 0 / 0 |
| Level 2 | 90 | 45.7 | 77.0 | -31.3 [-37.1, -25.1] | +2.2 [-2.2, +6.7] | 50.5 | 1 / 3 | 3 / 1 |
| Level 3 | 105 | 31.3 | 72.2 | -41.0 [-46.2, -35.5] | +0.0 [-3.8, +3.8] | 128.0 | 3 / 3 | 2 / 2 |
| Level 4 | 128 | 18.3 | 52.2 | -33.9 [-39.7, -28.1] | -10.2 [-16.4, -4.7] | >128 | 24 / 11 | 2 / 15 |
| Level 5 | 134 | 9.6 | 28.8 | -19.1 [-24.1, -14.7] | -9.0 [-14.9, -2.2] | >128 | 38 / 26 | 4 / 16 |
| All | 500 | 27.1 | 57.9 | -30.7 [-33.3, -28.0] | -4.6 [-7.2, -2.0] | >128 | 66 / 43 | 11 / 34 |

## 2. Where the corrections land (relative to “Original grader”)

Extra correct responses per condition, grouped by the share of the n responses the reference already credited on that problem. pass@k at large k changes only through the first row (problems the reference never credited).

### Base

| reference success on the problem | problems | Revised grader: extra correct responses (problems gaining) | Revised grader + code run: extra correct responses (problems gaining) |
|---|---|---|---|
| never (0) | 70 | 4 (2) | 6 (4) |
| rare (≤10%) | 148 | 140 (32) | 162 (38) |
| sometimes (10–50%] | 181 | 710 (106) | 719 (108) |
| usually (>50%) | 101 | 414 (79) | 429 (81) |

| reference success | Revised grader: Δpass@1 / Δpass@128 (points, all problems) | Revised grader + code run: Δpass@1 / Δpass@128 (points, all problems) |
|---|---|---|
| never (0) | +0.0 / +0.4 | +0.0 / +0.8 |
| rare (≤10%) | +0.2 / +0.0 | +0.3 / +0.0 |
| sometimes (10–50%] | +1.1 / +0.0 | +1.1 / +0.0 |
| usually (>50%) | +0.6 / +0.0 | +0.7 / +0.0 |

### RL

| reference success on the problem | problems | Revised grader: extra correct responses (problems gaining) | Revised grader + code run: extra correct responses (problems gaining) |
|---|---|---|---|
| never (0) | 44 | 115 (1) | 115 (1) |
| rare (≤10%) | 69 | 0 (0) | 0 (0) |
| sometimes (10–50%] | 107 | 16 (5) | 16 (5) |
| usually (>50%) | 280 | 8 (4) | 8 (4) |

| reference success | Revised grader: Δpass@1 / Δpass@128 (points, all problems) | Revised grader + code run: Δpass@1 / Δpass@128 (points, all problems) |
|---|---|---|
| never (0) | +0.2 / +0.2 | +0.2 / +0.2 |
| rare (≤10%) | +0.0 / +0.0 | +0.0 / +0.0 |
| sometimes (10–50%] | +0.0 / +0.0 | +0.0 / +0.0 |
| usually (>50%) | +0.0 / +0.0 | +0.0 / +0.0 |

## 3. Problems whose status changes

- Revised grader, Base: 2 problems never solved under the reference are now solved: 21 (L3, 1/128), 331 (L5, 3/128).
- Revised grader, RL: 1 problems never solved under the reference are now solved: 456 (L1, 115/128).
- Revised grader + code run, Base: 4 problems never solved under the reference are now solved: 21 (L3, 1/128), 130 (L4, 1/128), 286 (L5, 1/128), 331 (L5, 3/128).
- Revised grader + code run, RL: 1 problems never solved under the reference are now solved: 456 (L1, 115/128).

## 4. Coverage: problems only one model ever solves (in n samples)

- Original grader: only Base 10 (26 (L5, 9/128), 80 (L5, 3/128), 104 (L4, 3/128), 138 (L4, 1/128), 340 (L3, 7/128), 355 (L5, 1/128), 369 (L2, 13/128), 372 (L2, 4/128), 456 (L1, 26/128), 467 (L2, 1/128)); only RL 36 (15 (L5, 7/128), 43 (L5, 5/128), 94 (L5, 4/128), 126 (L4, 1/128), 130 (L4, 1/128), 153 (L4, 56/128), 164 (L2, 6/128), 201 (L4, 128/128), 205 (L3, 26/128), 217 (L4, 7/128), 236 (L4, 10/128), 242 (L5, 1/128), 248 (L4, 1/128), 251 (L5, 56/128), 291 (L4, 59/128), 294 (L4, 33/128), 295 (L3, 2/128), 298 (L4, 19/128), 306 (L5, 1/128), 313 (L5, 121/128), 331 (L5, 9/128), 361 (L4, 9/128), 371 (L5, 2/128), 408 (L5, 24/128), 412 (L4, 1/128), 419 (L4, 5/128), 423 (L5, 8/128), 431 (L4, 74/128), 445 (L4, 1/128), 450 (L5, 3/128), 459 (L5, 6/128), 470 (L5, 3/128), 478 (L5, 1/128), 490 (L5, 2/128), 491 (L5, 4/128), 495 (L4, 6/128)).
- Revised grader: only Base 10 (21 (L3, 1/128), 26 (L5, 10/128), 80 (L5, 3/128), 104 (L4, 3/128), 138 (L4, 2/128), 340 (L3, 7/128), 355 (L5, 1/128), 369 (L2, 18/128), 372 (L2, 4/128), 467 (L2, 1/128)); only RL 35 (15 (L5, 7/128), 43 (L5, 5/128), 94 (L5, 4/128), 126 (L4, 1/128), 130 (L4, 1/128), 153 (L4, 56/128), 164 (L2, 6/128), 201 (L4, 128/128), 205 (L3, 26/128), 217 (L4, 7/128), 236 (L4, 10/128), 242 (L5, 1/128), 248 (L4, 1/128), 251 (L5, 56/128), 291 (L4, 59/128), 294 (L4, 33/128), 295 (L3, 2/128), 298 (L4, 19/128), 306 (L5, 1/128), 313 (L5, 121/128), 361 (L4, 9/128), 371 (L5, 2/128), 408 (L5, 24/128), 412 (L4, 1/128), 419 (L4, 5/128), 423 (L5, 8/128), 431 (L4, 74/128), 445 (L4, 1/128), 450 (L5, 3/128), 459 (L5, 6/128), 470 (L5, 3/128), 478 (L5, 1/128), 490 (L5, 2/128), 491 (L5, 4/128), 495 (L4, 6/128)).
- Revised grader + code run: only Base 11 (21 (L3, 1/128), 26 (L5, 10/128), 80 (L5, 3/128), 104 (L4, 3/128), 138 (L4, 2/128), 286 (L5, 1/128), 340 (L3, 7/128), 355 (L5, 1/128), 369 (L2, 18/128), 372 (L2, 4/128), 467 (L2, 1/128)); only RL 34 (15 (L5, 7/128), 43 (L5, 5/128), 94 (L5, 4/128), 126 (L4, 1/128), 153 (L4, 56/128), 164 (L2, 6/128), 201 (L4, 128/128), 205 (L3, 26/128), 217 (L4, 7/128), 236 (L4, 10/128), 242 (L5, 1/128), 248 (L4, 1/128), 251 (L5, 56/128), 291 (L4, 59/128), 294 (L4, 33/128), 295 (L3, 2/128), 298 (L4, 19/128), 306 (L5, 1/128), 313 (L5, 121/128), 361 (L4, 9/128), 371 (L5, 2/128), 408 (L5, 24/128), 412 (L4, 1/128), 419 (L4, 5/128), 423 (L5, 8/128), 431 (L4, 74/128), 445 (L4, 1/128), 450 (L5, 3/128), 459 (L5, 6/128), 470 (L5, 3/128), 478 (L5, 1/128), 490 (L5, 2/128), 491 (L5, 4/128), 495 (L4, 6/128)).
