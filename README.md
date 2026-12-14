# Auditing the evaluation of "Does RL Really Incentivize Reasoning Capacity Beyond the Base Model?"

Final project for **Fundamentals of NLP (NYU, Fall 2026)**.
Team: Ganlin Liang, Haotong Wu, Yujun Yao.

We reproduce the MATH500 pass@k comparison of Yue et al. (2025) between Qwen2.5-7B (base)
and SimpleRL-Zoo-7B (RL), n = 128 samples per problem, and then check how much of the result
depends on the answer grader. The research questions:

- **RQ1** What fraction of the responses the original grader rejects are actually correct?
  (step 1: grader false negatives; step 2: plus answers left in unexecuted Python code)
- **RQ2** How large is the base–RL pass@1 gap after these corrections?
- **RQ3** Where does the crossover k (base overtakes RL) move?
- **RQ4** Do the RQ2/RQ3 results hold for the 1.5B pair and under a different prompt?

This repository is a fork of the authors' code ([LeapLabTHU/limit-of-RLVR](https://github.com/LeapLabTHU/limit-of-RLVR)).
Their original README is kept as [`ORIGINAL_README.md`](ORIGINAL_README.md).
**All of our work is in [`math/`](math/)**; `code/` and `static/` are the authors' and unused.

## Main results (MATH500, 500 problems, n = 128)

7B pair, Base − RL in points with 95% paired bootstrap CIs:

| Condition | Base pass@1 | RL pass@1 | Gap k=1 | Gap k=128 | Crossover k |
|---|---|---|---|---|---|
| Original grader | 61.5 | 77.8 | −16.4 [−18.2, −14.5] | +2.0 [+0.4, +3.6] | ≈15.0 |
| Revised grader | 63.3 | 78.2 | −14.9 [−16.8, −13.0] | +2.0 [+0.4, +3.6] | ≈14.4 |
| Revised grader + code run | 64.6 | 78.2 | −13.6 [−15.4, −11.7] | +3.6 [+1.8, +5.4] | ≈8.6 |

Script comments and some result files use the RQ numbering of our proposal (code execution = "RQ4", 1.5B = "RQ5"); the tables here follow the report.

1.5B pair (simple prompt): no crossover up to k = 128 under any condition
(k=128 gap −5.2 → −4.6). Full index of result files: [`math/results/README.md`](math/results/README.md).

## Where things are

| Path (under `math/`) | What it is |
|---|---|
| `results/` | All numbers in the report (pass@k tables with CIs, crossover, rescue counts, difficulty analysis). Start with `results/README.md`. |
| `figures/` | Figures used in the report |
| `annotation/GUIDELINE.md`, `annotation/labels/` | Labelling rules and the raw + final human labels (batch 1: 187 items, batch 2: 141 items, three annotators) |
| `subsets/` | The 200-problem stratified subset and the remaining 300 problems of MATH500 |
| `examples/math_eval/` | The authors' generation and grading code. Our only changes: the `abel-simple` prompt (used for 1.5B), `KEEP_MODEL_DIR` and `VLLM_DTYPE` options; grading code untouched |
| `docs/HPC_RUN.md` | Step-by-step run instructions on NYU HPC (Slurm + Singularity) |
| `docs/RUN_REST300_1.5B_team_notes_zh.md` | Internal team notes (Chinese) for splitting the 1.5B run |

Scripts, in pipeline order:

| Step | Script | Report |
|---|---|---|
| Environment (vLLM 0.6.3) | `setup_env.sh` | Setup |
| Generation, 128 samples/problem | `run_main.sh`, `slurm/main_experiment*.sbatch` (7B: qwen-boxed; 1.5B: `main_experiment_scale.sbatch`, abel-simple prompt) | Setup |
| pass@k + paired bootstrap | `passk_minimal.py` | RQ2–RQ4 |
| Grader audit | `audit_grader.py`, `analyze_responses.py`, `check_false_positives.py` | Method |
| Annotation sampling / summary | `make_annotation_sheet.py`, `make_batch2.py`, `make_annotation_html.py`, `summarize_annotation.py`, `analyze_batch2.py` | RQ1 |
| Revised grader (R1–R3) | `regrade.py` | RQ1–RQ3 |
| Running the code in responses | `run_code.py` | RQ1–RQ3 |
| Gap figure, difficulty analysis | `plot_gap.py`, `analyze_difficulty.py` | RQ3, RQ4 |
| 1.5B recheck of RL-only problems | `check_only_rl.py` | RQ4 |

`slurm/phase2_analysis.sbatch` (7B) and `slurm/analysis_pair.sbatch` (1.5B) run all the
analysis steps after generation, on CPU.

## Reproducing

1. Set up the environment and download the models (`Qwen/Qwen2.5-7B`,
   `hkust-nlp/Qwen-2.5-7B-SimpleRL-Zoo`; 1.5B: `Qwen/Qwen2.5-1.5B`,
   `hkust-nlp/Qwen-2.5-1.5B-SimpleRL-Zoo`) as in [`math/docs/HPC_RUN.md`](math/docs/HPC_RUN.md).
2. Generate: `sbatch slurm/main_experiment.sbatch` and `slurm/main_experiment_rest300.sbatch`
   (7B, 200 + 300 problems); `slurm/main_experiment_scale.sbatch` for 1.5B (200 problems by default; set
   `DATA_DIR=$PWD/subsets/math500_rest300` for the other 300).
   Settings: temperature 0.6, top-p 0.95, max 16k tokens, seed 1. One A100 per model.
3. Analyse: `sbatch slurm/phase2_analysis.sbatch` (7B) and `sbatch slurm/analysis_pair.sbatch` (1.5B).

The raw generations (one JSONL line per problem with 128 responses, several GB) are not in
the repository; the scripts above regenerate them.
