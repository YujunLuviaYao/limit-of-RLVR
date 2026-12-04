#!/bin/bash
# CPU analysis of one Base/RL pair: revised grader, code execution, pass@k under the three
# conditions, the Base-minus-RL figure and the per-difficulty / per-problem analysis.
# Steps whose outputs already exist are skipped, so resubmitting continues where it stopped.
#
# 1.5B pair (after slurm/main_experiment_scale.sbatch has finished):
#   cd ~/limit-of-RLVR/math && sbatch slurm/analysis_pair.sbatch
# 0.5B pair:
#   BASE=Qwen2.5-0.5B RL=SimpleRL-Zoo-0.5B P_OUT=$SCRATCH/rlvr/phase2_0.5B sbatch slurm/analysis_pair.sbatch
# 7B pair, per-difficulty analysis only (everything else already exists in phase2/):
#   BASE=Qwen2.5-7B RL=SimpleRL-Zoo-7B IN="$SCRATCH/rlvr/main_out*" P_OUT=$SCRATCH/rlvr/phase2 \
#       MERGE_LEVELS=0 sbatch slurm/analysis_pair.sbatch
#
# Look at / send back: $P_OUT/*.md, *.csv, *.png/pdf and $P_OUT/difficulty/.
#SBATCH --job-name=rlvr-pair
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=12
#SBATCH --mem=20G
#SBATCH --time=8:00:00
#SBATCH --requeue
#SBATCH --output=slurm/%x_%j.out
#SBATCH --account=ds_ga_1011-2026fa
#SBATCH --partition=n2c48m24

set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"
source slurm/singularity_env.sh
export BASE="${BASE:-Qwen2.5-1.5B}" RL="${RL:-SimpleRL-Zoo-1.5B}"
export IN="${IN:-$SCRATCH/rlvr/scale_out_simple}"
export P_OUT="${P_OUT:-$SCRATCH/rlvr/phase2_1.5B_simple}"
export MERGE_LEVELS="${MERGE_LEVELS:-1}"   # 200-problem subset: only 17 level-1 problems
export WORKERS="${SLURM_CPUS_PER_TASK:-12}"
mkdir -p "$P_OUT"
echo "Host: $(hostname)  pair: $BASE vs $RL  in: $IN  out: $P_OUT  workers: $WORKERS"

run_in_container '
    set -x
    B="$IN/$BASE/chunk_*/math500/*.jsonl"
    R="$IN/$RL/chunk_*/math500/*.jsonl"
    GB="$P_OUT/regraded/$BASE/math500/*.jsonl"
    GR="$P_OUT/regraded/$RL/math500/*.jsonl"
    TB="$P_OUT/code_exec/tool/$BASE/math500/*.jsonl"
    TR="$P_OUT/code_exec/tool/$RL/math500/*.jsonl"

    # revised grader (reuses models already re-graded) and code execution
    python regrade.py "$BASE=$B" "$RL=$R" --out_dir "$P_OUT/regraded" --workers "$WORKERS"
    [ -f "$P_OUT/code_exec/code_summary.md" ] || python run_code.py "$BASE=$GB" "$RL=$GR" \
        --out_dir "$P_OUT/code_exec" --workers "$WORKERS"

    # pass@k under the three conditions (paired bootstrap)
    [ -f "$P_OUT/passk_original.csv" ] || python passk_minimal.py --bootstrap 2000 --quiet \
        --csv "$P_OUT/passk_original.csv" "Base ($BASE)=$B" "RL ($RL)=$R" > "$P_OUT/passk_original.txt"
    [ -f "$P_OUT/passk_regraded.csv" ] || python passk_minimal.py --bootstrap 2000 --quiet \
        --csv "$P_OUT/passk_regraded.csv" "Base ($BASE)=$GB" "RL ($RL)=$GR" > "$P_OUT/passk_regraded.txt"
    [ -f "$P_OUT/passk_tool.csv" ] || python passk_minimal.py --bootstrap 2000 --quiet \
        --csv "$P_OUT/passk_tool.csv" "Base ($BASE)=$TB" "RL ($RL)=$TR" > "$P_OUT/passk_tool.txt"
    [ -f "$P_OUT/fig_gap_conditions.png" ] || python plot_gap.py --out "$P_OUT/fig_gap_conditions.png" \
        "Original grader=$P_OUT/passk_original.csv" "Revised grader=$P_OUT/passk_regraded.csv" \
        "Revised grader + code run=$P_OUT/passk_tool.csv" | tee "$P_OUT/crossover.txt"

    # per-difficulty and per-problem analysis
    ML=""; [ "$MERGE_LEVELS" = 1 ] && ML="--merge_levels"
    [ -f "$P_OUT/difficulty/difficulty_summary.md" ] || python analyze_difficulty.py $ML \
        --out_dir "$P_OUT/difficulty" --title "$BASE vs $RL" \
        "Original grader=$B::$R" "Revised grader=$GB::$GR" "Revised grader + code run=$TB::$TR"

    cp "$P_OUT/regraded/regrade_summary.md" "$P_OUT/code_exec/code_summary.md" "$P_OUT/" 2>/dev/null || true
    ls -la "$P_OUT" "$P_OUT/difficulty"
'
