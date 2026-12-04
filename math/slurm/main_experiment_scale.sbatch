#!/bin/bash
# Scale experiment: the smaller SimpleRL-Zoo pairs on the same 200-problem subset as the 7B run
# (subsets/math500_strat200_seed0, the problems batch 1 was drawn from), same sampling settings
# (n=128, T=0.6, top_p=0.95, 16k tokens). Prompt: SimpleRL-Zoo trained the 0.5B/1.5B models with
# its simple prompt, not the Qwen chat template, so the default here is TEMPLATE=abel-simple
# (with qwen-boxed the 1.5B base model degenerates into repeated tokens). One array task (one GPU) per model:
#   0 Qwen2.5-1.5B   1 SimpleRL-Zoo-1.5B   2 Qwen2.5-0.5B   3 SimpleRL-Zoo-0.5B
# Submit from the math/ directory:
#   cd ~/limit-of-RLVR/math && sbatch slurm/main_experiment_scale.sbatch          # 1.5B pair
#   sbatch --array=2-3 slurm/main_experiment_scale.sbatch                          # 0.5B pair
# Compute nodes may have no internet: download the models on a login node first, e.g.
#   python download_model.py Qwen/Qwen2.5-1.5B $SCRATCH/models/Qwen2.5-1.5B   (inside the container)
#   python download_model.py hkust-nlp/Qwen-2.5-1.5B-SimpleRL-Zoo $SCRATCH/models/SimpleRL-Zoo-1.5B
# (the folder name must match the name before "=" below).
# A task that hits the time limit can simply be resubmitted: finished chunks are skipped.
# Results go to $SCRATCH/rlvr/scale_out_simple/<name>/chunk_*/math500/*.jsonl (override with OUT_ROOT).
# Then run the CPU analysis: see slurm/analysis_pair.sbatch.
#SBATCH --job-name=rlvr-scale
#SBATCH --array=0-1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=12:00:00
#SBATCH --output=slurm/%x_%A_%a.out
#SBATCH --account=ds_ga_1011-2026fa
#SBATCH --partition=c12m85-a100-1

set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"
source slurm/singularity_env.sh
export DATA_DIR="${DATA_DIR:-$PWD/subsets/math500_strat200_seed0}"
export TEMPLATE="${TEMPLATE:-abel-simple}"
export OUT_ROOT="${OUT_ROOT:-$SCRATCH/rlvr/scale_out_simple}"

MODELS=(
    "Qwen2.5-1.5B=Qwen/Qwen2.5-1.5B"
    "SimpleRL-Zoo-1.5B=hkust-nlp/Qwen-2.5-1.5B-SimpleRL-Zoo"
    "Qwen2.5-0.5B=Qwen/Qwen2.5-0.5B"
    "SimpleRL-Zoo-0.5B=hkust-nlp/Qwen-2.5-0.5B-SimpleRL-Zoo"
)
ENTRY="${MODELS[$SLURM_ARRAY_TASK_ID]}"
export MODEL_NAME="${ENTRY%%=*}" MODEL_REPO="${ENTRY#*=}"
echo "Host: $(hostname)  Model: $MODEL_NAME  Template: $TEMPLATE  Data: $DATA_DIR  Out: $OUT_ROOT"

run_in_container '
    nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
    echo "Python: $(which python)"
    bash run_main.sh "$MODEL_NAME" "$MODEL_REPO"
'
