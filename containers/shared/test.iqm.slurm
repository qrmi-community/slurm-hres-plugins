#!/bin/bash

#SBATCH --job-name=hres-iqm-example
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --resources=garnet:1

echo "Starting at `date`"
echo "Running on hosts: $SLURM_NODELIST"
echo "Running on $SLURM_NNODES nodes."
echo "Running $SLURM_NTASKS tasks."
echo "Current working directory is `pwd`"

# Your script goes here
source /shared/pyenv_iqm/bin/activate
srun python /shared/qrmi/examples/qiskit_primitives/iqm/iqm_example.py
