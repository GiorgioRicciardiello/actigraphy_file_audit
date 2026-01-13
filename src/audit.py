"""
Audit Table Builder Module for Actigraphy File Audit System

This module constructs presence tables showing which files exist in which
storage locations. The output provides a comprehensive view of file distribution
across multiple directories.

Author: Riccardo Giacconi
Organization: Mount Sinai Sleep Research Center
Last Updated: January 2026
"""

import pandas as pd
from typing import Dict, Set


# ============================================================================
# AUDIT TABLE CONSTRUCTION
# ============================================================================

def build_presence_table(files_by_folder: Dict[str, Set[str]]) -> pd.DataFrame:
    """
    Build a DataFrame indicating the presence of each file in each folder.
    
    This function creates a comprehensive audit table where each row represents
    a unique file and each column represents a storage location. Boolean values
    indicate whether the file exists in that location.
    
    Args:
        files_by_folder (Dict[str, Set[str]]): Dictionary mapping folder names
            to sets of filenames found in those folders
            
    Returns:
        pd.DataFrame: Audit table with columns:
            - file (str): Filename
            - {folder_name} (bool): Presence in each folder
            - n_locations (int): Total number of locations where file exists
            
    Example:
        >>> files = {
        ...     "raw_actigraphy": {"file1.cwa", "file2.cwa"},
        ...     "second_batch": {"file2.cwa", "file3.cwa"}
        ... }
        >>> df = build_presence_table(files)
        >>> print(df)
              file  raw_actigraphy  second_batch  n_locations
        0  file1.cwa           True         False            1
        1  file2.cwa           True          True            2
        2  file3.cwa          False          True            1
        
    Note:
        Files are sorted alphabetically for consistent output.
        The n_locations column facilitates duplicate detection.
    """
    # Get union of all files across all folders
    all_files = set().union(*files_by_folder.values())

    # Build row for each unique file
    rows = []
    for fname in sorted(all_files):
        row = {"file": fname}
        # Check presence in each folder
        for folder_name, files in files_by_folder.items():
            row[folder_name] = fname in files
        rows.append(row)

    # Convert to DataFrame
    df = pd.DataFrame(rows)

    # Add summary column: total number of locations per file
    folder_cols = list(files_by_folder.keys())
    df["n_locations"] = df[folder_cols].sum(axis=1)

    return df
