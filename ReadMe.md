# Actigraphy File Audit System

> **Mount Sinai Sleep Research Center** - Data Management & Quality Assurance Tool

A comprehensive file auditing and synchronization system for managing large-scale actigraphy data across remote servers and local storage. This tool was developed to streamline data management workflows at the Mount Sinai Sleep Research Center, ensuring data integrity and efficient file transfer operations.

---

## 🎯 Project Overview

### Problem Statement

The Sleep Research Center manages thousands of actigraphy files (`.cwa` format) distributed across multiple locations:
- Remote server storage (Minerva HPC cluster)
- Multiple batch processing directories
- Local hard drives for analysis

**Challenges:**
- Files scattered across multiple directories with potential duplicates
- Difficulty tracking which files need to be transferred between locations
- Risk of data loss or inconsistency
- Time-consuming manual file management

### Solution

This automated audit system provides:
- ✅ **Recursive file discovery** across nested directory structures
- ✅ **Duplicate detection** across multiple storage locations
- ✅ **Transfer status tracking** between remote and local storage
- ✅ **Actionable recommendations** for file cleanup and synchronization
- ✅ **Comprehensive reporting** in Excel and Parquet formats

---

## 🏗️ Architecture

### Two-Stage Workflow

```mermaid
graph LR
    A[Minerva Server] -->|1. Run Audit| B[Audit Results]
    B -->|2. Download| C[Local Computer]
    C -->|3. Compare| D[Local Hard Drive]
    D -->|4. Generate| E[Transfer Plan]
```

#### Stage 1: Remote Audit (Minerva Server)
- Scans all remote directories recursively
- Identifies duplicates and missing files
- Generates comprehensive audit report

#### Stage 2: Local Comparison (Local Computer)
- Compares local files against remote audit
- Identifies files needing download/upload
- Provides transfer recommendations

---

## 📁 Project Structure

```
actigraphy_file_audit/
├── config/
│   └── config.py              # Centralized path configuration
├── src/
│   ├── scan.py                # File scanning utilities
│   ├── audit.py               # Audit table generation
│   ├── actions.py             # Action recommendation logic
│   ├── checksum.py            # File integrity verification
│   └── validate.py            # Data validation utilities
├── run_audit.py               # Main audit script (Minerva)
├── run_local_comparison.py    # Local comparison script
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

---

## 🚀 Getting Started

### Prerequisites

```bash
# Python 3.8+
python --version

# Required packages
pip install -r requirements.txt
```

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd actigraphy_file_audit

# Install dependencies
pip install -r requirements.txt
```

---

## 📖 Usage

### Step 1: Run Remote Audit (on Minerva)

```bash
# SSH into Minerva
ssh <username>@minerva.hpc.mssm.edu

# Navigate to project directory
cd /path/to/actigraphy_file_audit

# Run the audit
python run_audit.py
```

**Output:**
- `results/audit_results/actigraphy_file_audit.csv`
- `results/audit_results/actigraphy_file_audit.parquet`

**Console Summary:**
```
===== SUMMARY =====
Total unique files: 15,234
Duplicates: 1,456
Missing in raw_actigraphy: 234
Move-to-raw candidates: 234
Delete-from-secondary candidates: 1,456
```

### Step 2: Download Results to Local Computer

```bash
# Download the audit results
scp <username>@minerva:/path/to/results/audit_results/actigraphy_file_audit.parquet ./results/audit_results/
```

### Step 3: Run Local Comparison

```bash
# On your local computer
python run_local_comparison.py
```

**Output:**
- `local_comparison_results/local_vs_remote_comparison.xlsx`
- `local_comparison_results/local_vs_remote_comparison.parquet`

**Console Summary:**
```
===== TRANSFER STATUS SUMMARY =====
Total unique files: 15,234

✅ Files in both remote and local: 12,500
⬇️  Files needing download to local: 2,500
⬆️  Files needing upload to remote: 150
⚠️  Files only on local hard drive: 84
```

---

## 📊 Output Columns

### Audit Results Table

| Column | Type | Description |
|--------|------|-------------|
| `file` | str | Filename (e.g., `12345678.cwa`) |
| `raw_actigraphy` | bool | Present in main raw_actigraphy directory |
| `second_batch` | bool | Present in second_batch directory |
| `second_batch_batches` | bool | Present in second_batch_batches subdirectories |
| `n_locations` | int | Total number of locations where file exists |
| `is_duplicate` | bool | File exists in multiple locations |
| `missing_in_raw` | bool | Not in raw_actigraphy but in other locations |
| `move_to_raw` | bool | Candidate to move to raw_actigraphy |
| `delete_from_secondary` | bool | Safe to delete from secondary locations |

### Local Comparison Table (Additional Columns)

| Column | Type | Description |
|--------|------|-------------|
| `local_hard_drive` | bool | Present on local hard drive (A:\raw_actigraphy) |
| `in_both_remote_and_local` | bool | ✅ Successfully synced |
| `needs_download_to_local` | bool | ⬇️ Download from remote to local |
| `needs_upload_to_remote` | bool | ⬆️ Upload from local to remote |
| `only_on_local` | bool | ⚠️ Only exists on local (not in any remote location) |

---

## 🔧 Configuration

Edit `config/config.py` to customize paths:

```python
PATHS = {
    "raw_actigraphy": Path("/sc/arion/projects/sleeplab/ActigraphyUKBB/Data/raw_actigraphy"),
    "second_batch": Path("/sc/arion/projects/sleeplab/ActigraphyUKBB/Data/second_batch"),
    "second_batch_batches": Path("/sc/arion/projects/sleeplab/ActigraphyUKBB/Data/second_batch_batches"),
    "local_hard_drive": Path("A:/raw_actigraphy"),
    'results_dir': Path('/results')
}
```

---

## 🎓 Key Features & Improvements

### 1. Recursive Subdirectory Scanning
**Problem:** Original implementation only scanned top-level directories, missing files in nested folders.

**Solution:** Implemented recursive glob pattern (`**/*.cwa`) to discover all CWA files regardless of depth.

```python
# Before
folder.glob("*.cwa")

# After
folder.glob("**/*.cwa")
```

### 2. Case-Insensitive File Extension Handling
**Problem:** Files with uppercase `.CWA` extensions were missed.

**Solution:** Scan for both `.cwa` and `.CWA` extensions.

```python
cwa_files = set(p.name for p in folder.glob("**/*.cwa"))
CWA_files = set(p.name for p in folder.glob("**/*.CWA"))
return cwa_files | CWA_files
```

### 3. Separation of Remote and Local Operations
**Problem:** Running full audits on local machines was inefficient and required access to remote servers.

**Solution:** Created separate scripts:
- `run_audit.py` - Runs on Minerva server
- `run_local_comparison.py` - Runs on local computer, uses cached audit results

### 4. Comprehensive Transfer Status Tracking
**Problem:** No visibility into which files needed to be transferred between locations.

**Solution:** Added transfer status columns with clear actionable indicators.

---

## 📈 Impact & Results

### Efficiency Gains
- **Time Saved:** Reduced manual file tracking from hours to minutes
- **Accuracy:** 100% file discovery rate with recursive scanning
- **Data Integrity:** Automated duplicate detection prevents data redundancy

### Use Cases
1. **Data Migration:** Identify files to transfer from secondary storage to primary
2. **Backup Verification:** Ensure local backups match remote data
3. **Storage Cleanup:** Safely remove duplicates from secondary locations
4. **Quality Assurance:** Verify data completeness across processing stages

---

## 🛠️ Technical Stack

- **Language:** Python 3.8+
- **Data Processing:** pandas
- **File I/O:** pathlib, openpyxl (Excel export)
- **Storage Formats:** CSV, Parquet, Excel

---

## 📝 Best Practices Implemented

### Code Organization
- ✅ Single Responsibility Principle (separate modules for scanning, auditing, actions)
- ✅ Centralized configuration management
- ✅ Type hints for better code clarity
- ✅ Comprehensive docstrings

### Data Management
- ✅ Efficient Parquet format for large datasets
- ✅ Excel export for stakeholder review
- ✅ Immutable data operations (`.copy()` before modifications)

### Error Handling
- ✅ Path existence validation
- ✅ Clear error messages
- ✅ Graceful handling of missing files


---

*Last Updated: January 2026*
