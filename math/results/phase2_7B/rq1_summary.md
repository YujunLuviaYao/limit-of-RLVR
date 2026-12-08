# Annotation summary

## 1. Labels per model and sampling source (share of sampled items, Wilson 95% CI)

| model | source | n | A | B | C | D |
|---|---|---|---|---|---|---|
| Qwen2.5-7B | no_box | 80 | 23 (28.7%, 20.0%–39.5%) | 32 (40.0%, 30.0%–51.0%) | 25 (31.2%, 22.2%–42.1%) | 0 (0.0%, 0.0%–4.6%) |
| Qwen2.5-7B | boxed_random | 20 | 0 (0.0%, 0.0%–16.1%) | 0 (0.0%, 0.0%–16.1%) | 18 (90.0%, 69.9%–97.2%) | 2 (10.0%, 2.8%–30.1%) |
| Qwen2.5-7B | boxed_mv | 24 | 1 (4.2%, 0.7%–20.2%) | 2 (8.3%, 2.3%–25.8%) | 1 (4.2%, 0.7%–20.2%) | 20 (83.3%, 64.1%–93.3%) |
| Qwen2.5-7B | ALL | 124 | 24 (19.4%, 13.4%–27.2%) | 34 (27.4%, 20.3%–35.9%) | 44 (35.5%, 27.6%–44.2%) | 22 (17.7%, 12.0%–25.4%) |
| SimpleRL-Zoo-7B | no_box | 39 | 0 (0.0%, 0.0%–9.0%) | 0 (0.0%, 0.0%–9.0%) | 39 (100.0%, 91.0%–100.0%) | 0 (0.0%, 0.0%–9.0%) |
| SimpleRL-Zoo-7B | boxed_random | 20 | 1 (5.0%, 0.9%–23.6%) | 0 (0.0%, 0.0%–16.1%) | 19 (95.0%, 76.4%–99.1%) | 0 (0.0%, 0.0%–16.1%) |
| SimpleRL-Zoo-7B | boxed_mv | 4 | 0 (0.0%, 0.0%–49.0%) | 0 (0.0%, 0.0%–49.0%) | 0 (0.0%, 0.0%–49.0%) | 4 (100.0%, 51.0%–100.0%) |
| SimpleRL-Zoo-7B | ALL | 63 | 1 (1.6%, 0.3%–8.5%) | 0 (0.0%, 0.0%–5.7%) | 58 (92.1%, 82.7%–96.6%) | 4 (6.3%, 2.5%–15.2%) |

## 2. Population estimate, random strata (weighted by problem, 95% cluster-bootstrap CI)

| model | stratum | responses in stratum | A | B | C | D |
|---|---|---|---|---|---|---|
| Qwen2.5-7B | no_box | 1887 | 25.7% (13.7%–39.0%) | 36.9% (23.2%–51.0%) | 37.4% (23.5%–52.7%) | 0.0% (0.0%–0.0%) |
| Qwen2.5-7B | boxed_wrong | 7795 | 0.0% (0.0%–0.0%) | 0.0% (0.0%–0.0%) | 87.9% (69.2%–100.0%) | 12.1% (0.0%–30.8%) |
| SimpleRL-Zoo-7B | no_box | 102 | 0.0% (0.0%–0.0%) | 0.0% (0.0%–0.0%) | 100.0% (100.0%–100.0%) | 0.0% (0.0%–0.0%) |
| SimpleRL-Zoo-7B | boxed_wrong | 5276 | 8.4% (0.0%–25.7%) | 0.0% (0.0%–0.0%) | 91.6% (74.3%–100.0%) | 0.0% (0.0%–0.0%) |

## 3. Implied composition of all originally-wrong responses

Estimated number of responses (share of all responses). A+D = estimated false negatives of the original grader.

| model | responses | orig. correct | truncated | A | B | C | D | A+D (FN) | pass@1 orig → if A+D counted |
|---|---|---|---|---|---|---|---|---|---|
| Qwen2.5-7B | 25600 | 15918 (62.2%) | 0 (0.0%) | 484 (1.9%) | 697 (2.7%) | 7555 (29.5%) | 945 (3.7%) | 1430 (5.6%) | 62.2% → 67.8% |
| SimpleRL-Zoo-7B | 25600 | 20222 (79.0%) | 0 (0.0%) | 445 (1.7%) | 0 (0.0%) | 4933 (19.3%) | 0 (0.0%) | 445 (1.7%) | 79.0% → 80.7% |

Pass@1 here is the share of correct responses over all problems in the batch (the same as mean pass@1 because n is equal for every problem).

## 4. Agreement on shared items

20 items labelled by all 3 annotators: all agree on 19 (95.0%); mean pairwise agreement 96.7%; Fleiss' kappa 0.952.

- b1_0174: D/D/A → final D

## 5. Suggested prelabel vs final label

final label differs from the prelabel for 50/187 items (26.7%).

| prelabel \ final | A | B | C | D |
|---|---|---|---|---|
| A? | 23 | 8 | 25 | 0 |
| B? | 0 | 24 | 12 | 0 |
| C? | 1 | 0 | 64 | 0 |
| D? | 1 | 2 | 1 | 26 |

