#!/bin/bash
#SBATCH --job-name=hello-2nodes
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=1
#SBATCH --time=00:05:00
#SBATCH --output=/shared/hello-%j.out
# A 2-node job: each task prints its node and rank, then the job sums ranks with a shared file.
# On a GPU cluster add: #SBATCH --gres=gpu:8   (one full node of GPUs per task). Status: not run.
set -euo pipefail
echo "job $SLURM_JOB_ID on nodes: $SLURM_JOB_NODELIST"
# shellcheck disable=SC2016  # expand inside each task, not here
srun bash -c 'echo "rank $SLURM_PROCID of $SLURM_NTASKS on $(hostname)"; echo "$SLURM_PROCID" >> /shared/ranks-$SLURM_JOB_ID'
echo "sum of ranks: $(paste -sd+ "/shared/ranks-$SLURM_JOB_ID" | bc)"
