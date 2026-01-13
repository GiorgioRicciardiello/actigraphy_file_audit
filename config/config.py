"""
Configuration Module for Actigraphy File Audit System

This module centralizes all path configurations for the audit system.
No global variables should be defined elsewhere in the codebase.

Author: Riccardo Giacconi
Organization: Mount Sinai Sleep Research Center
Last Updated: January 2026
"""

from pathlib import Path

# ============================================================================
# PATH CONFIGURATION
# ============================================================================

PATHS = {
    # Primary storage location for raw actigraphy files (Minerva server)
    "raw_actigraphy": Path("/sc/arion/projects/sleeplab/ActigraphyUKBB/Data/raw_actigraphy"),
    
    # Secondary batch processing directory
    "second_batch": Path("/sc/arion/projects/sleeplab/ActigraphyUKBB/Data/second_batch"),
    
    # Batch processing directory with nested subdirectories
    "second_batch_batches": Path("/sc/arion/projects/sleeplab/ActigraphyUKBB/Data/second_batch_batches"),
    
    # Local hard drive path for file synchronization (local computer only)
    "local_hard_drive": Path("A:/raw_actigraphy"),
    
    # Output directory for audit results
    'results_dir': Path('/results')
}
