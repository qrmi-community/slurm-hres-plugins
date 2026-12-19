#!/bin/bash
#SBATCH --job-name=hres-e2e-fake_brisbane
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=1000
#SBATCH --time=00:15:00
#SBATCH --resources=fake_brisbane:1

set -euo pipefail

echo "Starting at $(date)"
echo "Running on hosts: $SLURM_NODELIST"

# shellcheck source=/dev/null
source /shared/pyenv/bin/activate
srun --export=ALL,E2E_SAMPLER="${E2E_SAMPLER:-executor}" python /shared/ci/test_sampler.py
