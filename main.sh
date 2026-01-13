#!/bin/bash
#BSUB -J copy_cwa
#BSUB -P acc_vascbrain
#BSUB -q long      # CPU queue instead of GPU
#BSUB -n 2        # 8 cores (enough for parallel copy threads)
#BSUB -R "rusage[mem=16000]"  # 8 GB RAM
#BSUB -R "span[hosts=1]"
#BSUB -W 48:00    # longer walltime for 100K files
#BSUB -oo /sc/arion/projects/sleeplab/ActigraphyUKBB/analysis_giocrm/actigraphy_file_audit/report_run_audit_out.out
#BSUB -eo /sc/arion/projects/sleeplab/ActigraphyUKBB/analysis_giocrm/actigraphy_file_audit/report_run_audit_err.err
#BSUB -L /bin/bash

# Load modules
module purge
module load anaconda3/2024.06

# Activate existing conda environment
source activate imgai

# Debug info
#echo "Running on $(hostname)"
#echo "CPUs: $LSB_DJOB_NUMPROC"
#python --version

# Run script
python -u /sc/arion/projects/sleeplab/ActigraphyUKBB/analysis_giocrm/actigraphy_file_audit/run_audit.py
