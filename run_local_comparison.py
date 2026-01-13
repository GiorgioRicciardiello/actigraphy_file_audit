"""
Local Comparison Script for Actigraphy File Audit System (Local Computer)

This script runs on the local computer to compare files on the local hard drive
against audit results from the Minerva server. It identifies which files need
to be transferred between local and remote storage.

Workflow:
    1. Download audit results from Minerva to local computer
    2. Run this script to compare local files against remote audit
    3. Review transfer recommendations and execute as needed

Usage:
    python run_local_comparison.py

Prerequisites:
    - Audit results file from Minerva (actigraphy_file_audit.parquet)
    - Local hard drive accessible at A:\raw_actigraphy

Output:
    - local_comparison_results/local_vs_remote_comparison.xlsx
    - local_comparison_results/local_vs_remote_comparison.parquet

Author: Riccardo Giacconi
Organization: Mount Sinai Sleep Research Center
Last Updated: January 2026
"""

from pathlib import Path
import pandas as pd
from config.config import PATHS
from src.scan import scan_cwa_files


# ============================================================================
# MAIN COMPARISON WORKFLOW
# ============================================================================

def main():
    """
    Execute the local vs remote comparison workflow.
    
    This function:
    1. Scans the local hard drive for CWA files
    2. Loads audit results from Minerva
    3. Compares local files against remote audit
    4. Calculates transfer status for each file
    5. Generates comprehensive comparison report
    6. Displays summary statistics and recommendations
    """
    print("="*60)
    print("LOCAL VS REMOTE COMPARISON")
    print("Mount Sinai Sleep Research Center")
    print("="*60)
    
    # ========================================================================
    # CONFIGURATION
    # ========================================================================
    # Local hard drive path
    local_path = PATHS.get("local_hard_drive", Path("A:/raw_actigraphy"))
    
    # Path to audit results from Minerva (adjust as needed)
    results_file = (Path(r'C:\Users\riccig01\OneDrive - The Mount Sinai Hospital\projects\during\actigraphy_file_audit\results').
                    joinpath("audit_results/actigraphy_file_audit.parquet"))

    # ========================================================================
    # STEP 1: VALIDATE INPUTS
    # ========================================================================
    print("\n[1/5] Validating inputs...")
    
    if not results_file.exists():
        print(f"❌ ERROR: Audit results file not found at {results_file}")
        print("Please copy the audit results from Minerva to this location first.")
        print("\nExpected file: audit_results/actigraphy_file_audit.parquet")
        return
    
    if not local_path.exists():
        print(f"❌ ERROR: Local path {local_path} does not exist!")
        return
    
    print(f"  ✓ Audit results found")
    print(f"  ✓ Local path accessible")
    
    # ========================================================================
    # STEP 2: SCAN LOCAL HARD DRIVE
    # ========================================================================
    print("\n[2/5] Scanning local hard drive...")
    local_files = scan_cwa_files(local_path)
    print(f"  - Found {len(local_files)} CWA files on local hard drive")
    
    # ========================================================================
    # STEP 3: LOAD REMOTE AUDIT RESULTS
    # ========================================================================
    print("\n[3/5] Loading audit results from Minerva...")
    df_remote = pd.read_parquet(results_file)
    print(f"  - Loaded audit data for {len(df_remote)} files from Minerva")
    
    # ========================================================================
    # STEP 4: COMPARE AND CALCULATE TRANSFER STATUS
    # ========================================================================
    print("\n[4/5] Comparing local vs remote...")
    
    # Add local_hard_drive column to the remote audit results
    df_remote["local_hard_drive"] = df_remote["file"].isin(local_files)
    
    # Calculate transfer status columns
    # Files present in both remote raw_actigraphy AND local hard drive
    df_remote["in_both_remote_and_local"] = df_remote["raw_actigraphy"] & df_remote["local_hard_drive"]
    
    # Files in remote raw_actigraphy but NOT on local hard drive (needs download)
    df_remote["needs_download_to_local"] = df_remote["raw_actigraphy"] & (~df_remote["local_hard_drive"])
    
    # Files on local hard drive but NOT in remote raw_actigraphy (needs upload)
    df_remote["needs_upload_to_remote"] = (~df_remote["raw_actigraphy"]) & df_remote["local_hard_drive"]
    
    # Files only on local hard drive (nowhere else)
    df_remote["only_on_local"] = df_remote["local_hard_drive"] & (~df_remote["raw_actigraphy"]) & \
                                  (~df_remote["second_batch"]) & (~df_remote["second_batch_batches"])
    
    # ========================================================================
    # HANDLE FILES ONLY ON LOCAL (NOT IN REMOTE AUDIT)
    # ========================================================================
    # Files on local that are not in the remote audit at all
    remote_files = set(df_remote["file"])
    local_only_new = local_files - remote_files
    
    if local_only_new:
        print(f"  ⚠️  Found {len(local_only_new)} files on local that are NOT in the Minerva audit")
        
        # Add these files to the dataframe
        new_rows = []
        for fname in local_only_new:
            new_rows.append({
                "file": fname,
                "raw_actigraphy": False,
                "second_batch": False,
                "second_batch_batches": False,
                "n_locations": 0,
                "is_duplicate": False,
                "missing_in_raw": False,
                "move_to_raw": False,
                "delete_from_secondary": False,
                "local_hard_drive": True,
                "in_both_remote_and_local": False,
                "needs_download_to_local": False,
                "needs_upload_to_remote": False,
                "only_on_local": True
            })
        df_new = pd.DataFrame(new_rows)
        df_remote = pd.concat([df_remote, df_new], ignore_index=True)
    
    # ========================================================================
    # STEP 5: SAVE COMPARISON RESULTS
    # ========================================================================
    print("\n[5/5] Saving comparison results...")
    output_dir = Path("./local_comparison_results")
    output_dir.mkdir(exist_ok=True)
    
    df_remote.to_excel(output_dir / "local_vs_remote_comparison.xlsx", index=False)
    df_remote.to_parquet(output_dir / "local_vs_remote_comparison.parquet", index=False)
    print(f"  - Saved to: {output_dir}")
    
    # ========================================================================
    # DISPLAY SUMMARY STATISTICS
    # ========================================================================
    print("\n" + "="*60)
    print("TRANSFER STATUS SUMMARY")
    print("="*60)
    print(f"Total unique files: {len(df_remote)}")
    print(f"\n✅ Files in both remote and local: {df_remote['in_both_remote_and_local'].sum()}")
    print(f"⬇️  Files needing download to local: {df_remote['needs_download_to_local'].sum()}")
    print(f"⬆️  Files needing upload to remote: {df_remote['needs_upload_to_remote'].sum()}")
    print(f"⚠️  Files only on local hard drive: {df_remote['only_on_local'].sum()}")
    
    # Additional statistics
    print(f"\n📊 Remote Statistics:")
    print(f"   - Files in raw_actigraphy: {df_remote['raw_actigraphy'].sum()}")
    print(f"   - Files in second_batch: {df_remote['second_batch'].sum()}")
    print(f"   - Files in second_batch_batches: {df_remote['second_batch_batches'].sum()}")
    print(f"\n💾 Local Statistics:")
    print(f"   - Files on local hard drive: {df_remote['local_hard_drive'].sum()}")
    
    # ========================================================================
    # SHOW ACTIONABLE FILE LISTS
    # ========================================================================
    # Show files that need action (first 10 of each category)
    if df_remote['needs_download_to_local'].sum() > 0:
        print(f"\n📥 Files to download (showing first 10):")
        download_files = df_remote[df_remote['needs_download_to_local']]['file'].head(10).tolist()
        for f in download_files:
            print(f"   - {f}")
        if df_remote['needs_download_to_local'].sum() > 10:
            print(f"   ... and {df_remote['needs_download_to_local'].sum() - 10} more")
    
    if df_remote['needs_upload_to_remote'].sum() > 0:
        print(f"\n📤 Files to upload (showing first 10):")
        upload_files = df_remote[df_remote['needs_upload_to_remote']]['file'].head(10).tolist()
        for f in upload_files:
            print(f"   - {f}")
        if df_remote['needs_upload_to_remote'].sum() > 10:
            print(f"   ... and {df_remote['needs_upload_to_remote'].sum() - 10} more")
    
    print(f"\n✅ Comparison complete! Results saved to:")
    print(f"   {output_dir / 'local_vs_remote_comparison.xlsx'}")
    print("="*60)


if __name__ == "__main__":
    main()
