# 1.5B 剩下 300 题：组员运行说明

200 题由 Yujun 跑（abel-simple prompt 重跑中）。剩下 300 题分给两个人：Ganlin 跑 base（`--array=0`），Haotong 跑 RL（`--array=1`）。
采样设置和 7B 一致（n=128，T=0.6，top_p=0.95，16k token，seed 1），prompt 用 SimpleRL-Zoo 训练小模型时的简单 prompt（abel-simple，sbatch 默认值），不要改任何参数。

## Yujun 先做一次：开放读取权限

组员直接用 Yujun 的环境（overlay）和已经下载好的模型，不用自己装环境、下模型。只读，不会改动 Yujun 的文件。

```bash
for u in gl2587 hw2933; do
  setfacl -m u:$u:x /scratch/yy4107 /scratch/yy4107/rlvr
  setfacl -m u:$u:r /scratch/yy4107/rlvr/overlay-25GB-500K.ext3
  setfacl -R -m u:$u:rX /scratch/yy4107/models/Qwen2.5-1.5B /scratch/yy4107/models/SimpleRL-Zoo-1.5B
  setfacl -m u:$u:x /scratch/yy4107/models
done
```

## 组员：第一次准备

```bash
cd ~ && git clone https://github.com/YujunLuviaYao/limit-of-RLVR.git
cd ~/limit-of-RLVR && git checkout claude/hopeful-fermat-5zkwvb && cd math
ls -l /scratch/yy4107/rlvr/overlay-25GB-500K.ext3 /scratch/yy4107/models/Qwen2.5-1.5B/config.json
```

最后一行能列出两个文件，说明权限没问题。仓库如果是私有的，需要 Yujun 先在 GitHub 上把你加为 collaborator。

## 组员：提交任务（在 `~/limit-of-RLVR/math` 下）

下面的变量让任务使用 Yujun 的环境和模型，结果写到你自己的 `$SCRATCH/rlvr/scale_out_simple_rest300`。
每个任务跑 2 块（每块 50 题），3 个任务覆盖全部 300 题。

Ganlin（base，每个任务约 11 小时）：

```bash
for c in "0 50" "100 150" "200 250"; do OVERLAY=/scratch/yy4107/rlvr/overlay-25GB-500K.ext3 MODELS_DIR=/scratch/yy4107/models DATA_DIR=$PWD/subsets/math500_rest300 OUT_ROOT=$SCRATCH/rlvr/scale_out_simple_rest300 ONLY_CHUNKS="$c" sbatch --array=0 --time=24:00:00 slurm/main_experiment_scale.sbatch; done
```

Haotong（RL，每个任务约 7 小时）：

```bash
for c in "0 50" "100 150" "200 250"; do OVERLAY=/scratch/yy4107/rlvr/overlay-25GB-500K.ext3 MODELS_DIR=/scratch/yy4107/models DATA_DIR=$PWD/subsets/math500_rest300 OUT_ROOT=$SCRATCH/rlvr/scale_out_simple_rest300 ONLY_CHUNKS="$c" sbatch --array=1 --time=24:00:00 slurm/main_experiment_scale.sbatch; done
```

## 组员：检查进度

```bash
squeue -u $USER
grep -h ">>> chunk" slurm/rlvr-scale_*.out
```

每个日志里应该看到自己那两块的 `finished in ...`。任务如果 TIMEOUT 或被取消，用同一条命令重新提交，已完成的块会自动跳过。

## 跑完以后：交给 Yujun

组员开放结果的读取权限（Ganlin 把 `Qwen2.5-1.5B` 换成自己的文件夹名，Haotong 是 `SimpleRL-Zoo-1.5B`）：

```bash
setfacl -m u:yy4107:x $SCRATCH $SCRATCH/rlvr
setfacl -R -m u:yy4107:rX $SCRATCH/rlvr/scale_out_simple_rest300
```

Yujun 复制过来，然后跑 500 题的分析：

```bash
mkdir -p $SCRATCH/rlvr/scale_out_simple_rest300
cp -r /scratch/gl2587/rlvr/scale_out_simple_rest300/Qwen2.5-1.5B $SCRATCH/rlvr/scale_out_simple_rest300/
cp -r /scratch/hw2933/rlvr/scale_out_simple_rest300/SimpleRL-Zoo-1.5B $SCRATCH/rlvr/scale_out_simple_rest300/
ls $SCRATCH/rlvr/scale_out_simple_rest300/*/chunk_*/math500/*_metrics.json | wc -l    # 应为 12
IN="$SCRATCH/rlvr/scale_out_simple*" P_OUT=$SCRATCH/rlvr/phase2_1.5B_simple_500 MERGE_LEVELS=0 sbatch slurm/analysis_pair.sbatch
```
