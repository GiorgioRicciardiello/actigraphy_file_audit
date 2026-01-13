"""
Action Annotation Module for Actigraphy File Audit System

This module encodes explicit operational decisions for file management,
including duplicate detection, missing file identification, and safe
cleanup recommendations.

Safety Principles:
    - All operations are read-only
    - Explicit action flags for transparency
    - Conservative deletion criteria
    - Preservation of data integrity

Author: Riccardo Giacconi
Organization: Mount Sinai Sleep Research Center
Last Updated: January 2026
"""

import pandas as pd


# ============================================================================
# ACTION RECOMMENDATION FUNCTIONS
# ============================================================================

def annotate_actions(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add action flags for safe cleanup planning and file management.
    
    This function analyzes the presence table and adds boolean columns
    indicating recommended actions for each file. All recommendations
    are conservative to prevent data loss.
    
    Args:
        df (pd.DataFrame): Presence table from build_presence_table()
            Must contain columns: file, raw_actigraphy, second_batch,
            second_batch_batches, n_locations
            
    Returns:
        pd.DataFrame: Enhanced table with additional action columns:
            - missing_in_raw (bool): File not in raw_actigraphy but
              exists in other remote locations
            - is_duplicate (bool): File exists in multiple locations
            - delete_from_secondary (bool): Safe to delete from
              secondary locations (present in raw_actigraphy)
            - move_to_raw (bool): Candidate to move to raw_actigraphy
              
    Example:
        >>> df = build_presence_table(files_by_folder)
        >>> df = annotate_actions(df)
        >>> files_to_delete = df[df['delete_from_secondary']]
        
    Safety Notes:
        - delete_from_secondary is only True if file exists in raw_actigraphy
        - move_to_raw identifies files missing from primary storage
        - All operations require manual review before execution
    """
    # Create copy to avoid modifying original DataFrame
    df = df.copy()

    # ========================================================================
    # MISSING FILE DETECTION
    # ========================================================================
    # Files NOT in raw_actigraphy but present elsewhere
    # These may need to be moved to primary storage
    df["missing_in_raw"] = (~df["raw_actigraphy"]) & (
        df["second_batch"] | df["second_batch_batches"]
    )

    # ========================================================================
    # DUPLICATE DETECTION
    # ========================================================================
    # True duplicates (present in >1 location)
    # Requires verification before cleanup
    df["is_duplicate"] = df["n_locations"] > 1

    # ========================================================================
    # SAFE DELETION CANDIDATES
    # ========================================================================
    # Safe deletion candidates (present in raw + elsewhere)
    # Only recommend deletion if file is safely stored in primary location
    df["delete_from_secondary"] = (
        df["raw_actigraphy"] & (df["n_locations"] > 1)
    )

    # ========================================================================
    # MOVE RECOMMENDATIONS
    # ========================================================================
    # Candidates to MOVE into raw_actigraphy
    # Files that should be in primary storage but aren't
    df["move_to_raw"] = df["missing_in_raw"]

    return df
