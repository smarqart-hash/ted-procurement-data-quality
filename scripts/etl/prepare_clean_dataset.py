"""Bereinigt den TED-Datensatz fuer Phase 2.

Regeln:
1. Exakte Duplikate entfernen
2. Negative/Null-Werte bei VALUE_EURO entfernen
3. data_source Feld hinzufuegen

Verwendung:
    python scripts/etl/prepare_clean_dataset.py
"""

import hashlib
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "ted_cpv45_de_2018_2023.parquet"
CLEAN_PATH = PROJECT_ROOT / "data" / "processed" / "ted_cpv45_de_2018_2023_clean.parquet"
CHECKSUMS_FILE = PROJECT_ROOT / "data" / "checksums.sha256"


@dataclass
class CleaningResult:
    """Ergebnis der Bereinigung."""

    df_clean: pd.DataFrame
    records_input: int
    records_output: int
    duplicates_removed: int
    negative_values_removed: int
    cleaning_log: list[str]


def clean_dataset(df: pd.DataFrame) -> CleaningResult:
    """Bereinigt den TED-DataFrame.

    Schritte:
    1. Exakte Duplikate entfernen (alle Spalten)
    2. Records mit VALUE_EURO <= 0 entfernen (behalten wenn null)
    3. data_source Feld hinzufuegen
    """
    log = []
    n_input = len(df)

    # 1. Exakte Duplikate entfernen
    df_clean = df.drop_duplicates()
    n_dups = n_input - len(df_clean)
    log.append(f"Exakte Duplikate entfernt: {n_dups}")

    # 2. Negative/Null-Werte bei VALUE_EURO
    neg_mask = df_clean["VALUE_EURO"].notna() & (df_clean["VALUE_EURO"] <= 0)
    n_neg = int(neg_mask.sum())
    df_clean = df_clean[~neg_mask].copy()
    log.append(f"Negative/Null VALUE_EURO entfernt: {n_neg}")

    # 3. data_source Feld
    df_clean = df_clean.assign(data_source="ted_csv")
    log.append("data_source='ted_csv' hinzugefuegt")

    return CleaningResult(
        df_clean=df_clean,
        records_input=n_input,
        records_output=len(df_clean),
        duplicates_removed=n_dups,
        negative_values_removed=n_neg,
        cleaning_log=log,
    )


def compute_sha256(filepath: Path) -> str:
    """Berechnet SHA-256 Hash einer Datei."""
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def save_checksum(filepath: Path, hash_value: str) -> None:
    """Speichert/aktualisiert SHA-256 Hash in checksums.sha256."""
    existing_lines = []
    if CHECKSUMS_FILE.exists():
        existing_lines = [
            line
            for line in CHECKSUMS_FILE.read_text().splitlines()
            if line.strip() and not line.strip().endswith(f"  {filepath.name}")
        ]
    existing_lines.append(f"{hash_value}  {filepath.name}")
    CHECKSUMS_FILE.write_text("\n".join(existing_lines) + "\n")


if __name__ == "__main__":
    print(f"Lade {RAW_PATH}...")
    df = pd.read_parquet(RAW_PATH)
    print(f"Records geladen: {len(df):,}")

    result = clean_dataset(df)

    for entry in result.cleaning_log:
        print(f"  {entry}")

    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    result.df_clean.to_parquet(CLEAN_PATH, index=False)
    print(f"\nGespeichert: {CLEAN_PATH}")
    print(f"Records: {result.records_input:,} -> {result.records_output:,}")

    hash_value = compute_sha256(CLEAN_PATH)
    save_checksum(CLEAN_PATH, hash_value)
    print(f"SHA-256: {hash_value}")
