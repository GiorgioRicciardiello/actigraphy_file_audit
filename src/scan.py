"""
File Scanner Module for Actigraphy File Audit System

This module provides utilities for scanning directories and discovering
actigraphy files (.cwa/.CWA) with support for recursive subdirectory traversal.

Key Features:
    - Recursive directory scanning
    - Case-insensitive file extension matching
    - Efficient set-based file discovery

Author: Riccardo Giacconi
Organization: Mount Sinai Sleep Research Center
Last Updated: January 2026
"""

from pathlib import Path
from typing import Set


# ============================================================================
# FILE SCANNING FUNCTIONS
# ============================================================================

def scan_cwa_files(folder: Path) -> Set[str]:
    """
    Recursively scan a directory for actigraphy files (.cwa/.CWA).
    
    This function searches through all subdirectories to find CWA files,
    handling both lowercase and uppercase file extensions. This is critical
    for discovering files in nested batch processing directories.
    
    Args:
        folder (Path): Root directory to scan for CWA files
        
    Returns:
        Set[str]: Set of CWA filenames (name only, no path)
        
    Raises:
        FileNotFoundError: If the specified folder does not exist
        
    Example:
        >>> from pathlib import Path
        >>> files = scan_cwa_files(Path("/data/actigraphy"))
        >>> print(f"Found {len(files)} CWA files")
        Found 1234 CWA files
        
    Note:
        The function uses glob pattern "**/*.cwa" for recursive search.
        Files are returned as filenames only (e.g., "12345678.cwa"),
        not full paths, to facilitate comparison across directories.
    """
    # Validate that the folder exists
    if not folder.exists():
        raise FileNotFoundError(f"Folder not found: {folder}")

    # Search for both lowercase and uppercase extensions
    # Using ** for recursive subdirectory traversal
    cwa_files = set(p.name for p in folder.glob("**/*.cwa"))
    CWA_files = set(p.name for p in folder.glob("**/*.CWA"))
    
    # Return union of both sets
    return cwa_files | CWA_files
