import pandas as pd
from config.config import PATHS
from checksum import compute_checksums


def run_checksum_validation(df: pd.DataFrame) -> pd.DataFrame:
    """
    For files present in >1 location, verify byte-level identity.
    """

    records = []

    for _, row in df.iterrows():
        if row["n_locations"] <= 1:
            continue

        checksums = compute_checksums(row["file"], PATHS)
        unique_hashes = {v for v in checksums.values() if v is not None}

        records.append({
            "file": row["file"],
            **{f"sha256_{k}": v for k, v in checksums.items()},
            "checksum_match": len(unique_hashes) == 1,
        })

    return pd.DataFrame(records)


if __name__ == "__main__":
    audit_df = pd.read_csv(
        PATHS["raw_actigraphy"].parent / "audit_results" / "actigraphy_file_audit.csv"
    )

    checksum_df = run_checksum_validation(audit_df)

    out = PATHS["raw_actigraphy"].parent / "audit_results" / "checksum_validation.csv"
    checksum_df.to_csv(out, index=False)

    print("Checksum validation complete")
    print(f"Saved to: {out}")
    print("Mismatches:")
    print(checksum_df[~checksum_df["checksum_match"]])
