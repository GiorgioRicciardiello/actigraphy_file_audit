"""
Main Audit Script for Actigraphy File Audit System (Remote Server)

This script performs a comprehensive audit of actigraphy files across multiple
remote storage locations on the Minerva HPC cluster. It scans directories,
identifies duplicates, and generates actionable recommendations for file management.

Usage:
    python run_audit.py

Output:
    - results/audit_results/actigraphy_file_audit.csv
    - results/audit_results/actigraphy_file_audit.parquet

Author: Riccardo Giacconi
Organization: Mount Sinai Sleep Research Center
Last Updated: January 2026
"""

from config.config import PATHS
from src.scan import scan_cwa_files
from src.audit import build_presence_table
from src.actions import annotate_actions


# ============================================================================
# MAIN AUDIT WORKFLOW
# ============================================================================

def main():
    """
    Execute the complete audit workflow.
    
    This function orchestrates the entire audit process:
    1. Scan all configured directories for CWA files
    2. Build presence table showing file distribution
    3. Annotate with action recommendations
    4. Save results in multiple formats
    5. Display summary statistics
    
    The function excludes 'results_dir' and 'local_hard_drive' from scanning
    as these are output and local-only paths respectively.
    """
    print("="*60)
    print("ACTIGRAPHY FILE AUDIT SYSTEM")
    print("Mount Sinai Sleep Research Center")
    print("="*60)
    
    # ========================================================================
    # STEP 1: SCAN ALL DIRECTORIES
    # ========================================================================
    print("\n[1/4] Scanning directories for CWA files...")
    
    # Scan each configured path (excluding results_dir and local_hard_drive)
    files_by_folder = {
        name: scan_cwa_files(path)
        for name, path in PATHS.items()
        if name not in ['results_dir', 'local_hard_drive']
    }
    
    # Display scan results
    for folder_name, files in files_by_folder.items():
        print(f"  - {folder_name}: {len(files)} files")

    # ========================================================================
    # STEP 2: BUILD PRESENCE TABLE
    # ========================================================================
    print("\n[2/4] Building presence table...")
    df = build_presence_table(files_by_folder)
    print(f"  - Total unique files: {len(df)}")
    
    # ========================================================================
    # STEP 3: ANNOTATE WITH ACTIONS
    # ========================================================================
    print("\n[3/4] Annotating action recommendations...")
    df = annotate_actions(df)

    # ========================================================================
    # STEP 4: SAVE RESULTS
    # ========================================================================
    print("\n[4/4] Saving results...")
    out_dir = PATHS["results_dir"] / "audit_results"
    out_dir.mkdir(exist_ok=True, parents=True)

    # Save in multiple formats for different use cases
    df.to_csv(out_dir / "actigraphy_file_audit.csv", index=False)
    df.to_parquet(out_dir / "actigraphy_file_audit.parquet", index=False)
    print(f"  - Saved to: {out_dir}")

    # ========================================================================
    # DISPLAY SUMMARY STATISTICS
    # ========================================================================
    print("\n" + "="*60)
    print("AUDIT SUMMARY")
    print("="*60)
    print(f"Total unique files: {len(df)}")
    print(f"Duplicates: {df['is_duplicate'].sum()}")
    print(f"Missing in raw_actigraphy: {df['missing_in_raw'].sum()}")
    print(f"Move-to-raw candidates: {df['move_to_raw'].sum()}")
    print(f"Delete-from-secondary candidates: {df['delete_from_secondary'].sum()}")

    print(f"\n✅ Audit complete! Results saved to:")
    print(f"   {out_dir / 'actigraphy_file_audit.csv'}")
    print("="*60)


if __name__ == "__main__":
    main()
