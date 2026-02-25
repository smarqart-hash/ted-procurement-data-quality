# scripts/utils/data_checks.py
"""Daten-Integritaetschecks fuer TED-Vergabedaten."""

import pandas as pd


def check_duplicates(df: pd.DataFrame, id_col: str) -> dict:
    """Prueft auf Duplikate anhand einer ID-Spalte.

    Returns:
        Dict mit n_duplicates, n_total, duplicate_ids
    """
    counts = df[id_col].value_counts()
    duplicates = counts[counts > 1]
    return {
        "n_total": len(df),
        "n_unique": int(counts.count()),
        "n_duplicates": int(duplicates.sum() - len(duplicates)),
        "duplicate_ids": list(duplicates.index),
    }


def check_analysis_level(df: pd.DataFrame) -> dict:
    """Bestimmt ob Daten auf Lot- oder Notice-Ebene vorliegen.

    Returns:
        Dict mit level ("lot"/"notice"), records_per_notice (Median, Max)
    """
    if "ID_NOTICE_CAN" not in df.columns:
        return {"level": "unknown", "reason": "ID_NOTICE_CAN fehlt"}

    records_per_notice = df["ID_NOTICE_CAN"].value_counts()
    median_per_notice = float(records_per_notice.median())
    max_per_notice = int(records_per_notice.max())
    multi_record = int((records_per_notice > 1).sum())

    level = "lot" if multi_record > len(records_per_notice) * 0.1 else "notice"

    return {
        "level": level,
        "median_records_per_notice": median_per_notice,
        "max_records_per_notice": max_per_notice,
        "notices_with_multiple_records": multi_record,
        "total_notices": len(records_per_notice),
    }
