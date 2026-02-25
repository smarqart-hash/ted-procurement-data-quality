"""TED-CSV entpacken, filtern (CPV 45, DE, 2018-2023) und als Parquet speichern.

Verwendung:
    python scripts/etl/download_ted_csv.py --explore data/raw/ted-contract-award-notices-2018-2023.zip
    python scripts/etl/download_ted_csv.py --process data/raw/ted-contract-award-notices-2018-2023.zip
"""

import argparse
import hashlib
import sys
import zipfile
from pathlib import Path

import pandas as pd
from tqdm import tqdm


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
CHECKSUMS_FILE = PROJECT_ROOT / "data" / "checksums.sha256"
OUTPUT_FILE = RAW_DIR / "ted_cpv45_de_2018_2023.parquet"


def compute_sha256(filepath: Path) -> str:
    """Berechnet SHA-256 Hash einer Datei."""
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def save_checksum(filepath: Path, hash_value: str) -> None:
    """Speichert SHA-256 Hash in checksums.sha256."""
    filename = filepath.name
    existing_lines: list[str] = []
    if CHECKSUMS_FILE.exists():
        existing_lines = [
            line
            for line in CHECKSUMS_FILE.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().endswith(f"  {filename}")
        ]
    existing_lines.append(f"{hash_value}  {filename}")
    CHECKSUMS_FILE.write_text("\n".join(existing_lines) + "\n", encoding="utf-8")


def list_zip_contents(zip_path: Path) -> list[str]:
    """Listet alle CSV-Dateien im ZIP auf."""
    with zipfile.ZipFile(zip_path) as zf:
        return [n for n in zf.namelist() if n.lower().endswith(".csv")]


def explore_zip(zip_path: Path) -> None:
    """Zeigt ZIP-Inhalt und Spaltenstruktur der CSVs."""
    print(f"=== ZIP: {zip_path} ===\n")
    csv_files = list_zip_contents(zip_path)
    print(f"CSV-Dateien im ZIP: {len(csv_files)}")
    for name in csv_files:
        print(f"  - {name}")
    print()

    with zipfile.ZipFile(zip_path) as zf:
        # Erste 3 CSVs explorieren
        for csv_name in csv_files[:3]:
            print(f"\n--- {csv_name} ---")
            with zf.open(csv_name) as f:
                df = pd.read_csv(f, nrows=500, low_memory=False, encoding="utf-8")
            print(f"Spalten ({len(df.columns)}):")
            for col in sorted(df.columns):
                non_null = df[col].notna().sum()
                sample = (
                    str(df[col].dropna().iloc[0])[:60] if non_null > 0 else "N/A"
                )
                print(f"  {col}: {non_null}/500 non-null | Beispiel: {sample}")
            print(f"\nZeilen: {len(df)}")


def process_zip(
    zip_path: Path,
    cpv_col: str = "CPV",
    country_col: str = "ISO_COUNTRY_CODE",
    date_col: str = "DT_DISPATCH",
) -> None:
    """Filtert alle CSVs im ZIP und speichert als Parquet."""
    csv_files = list_zip_contents(zip_path)
    print(f"Verarbeite {len(csv_files)} CSV-Dateien aus {zip_path.name}...")

    all_filtered: list[pd.DataFrame] = []
    total_raw = 0

    with zipfile.ZipFile(zip_path) as zf:
        for csv_name in tqdm(csv_files, desc="CSV-Dateien"):
            with zf.open(csv_name) as f:
                # Chunkweise lesen fuer grosse Dateien
                for chunk in pd.read_csv(
                    f, chunksize=50000, low_memory=False, encoding="utf-8"
                ):
                    total_raw += len(chunk)

                    # CPV 45 filtern
                    if cpv_col not in chunk.columns:
                        print(
                            f"  WARNUNG: Spalte '{cpv_col}' nicht in {csv_name}"
                        )
                        continue
                    mask_cpv = chunk[cpv_col].astype(str).str.startswith("45")

                    # Land DE filtern
                    if country_col not in chunk.columns:
                        print(
                            f"  WARNUNG: Spalte '{country_col}' nicht in {csv_name}"
                        )
                        continue
                    mask_country = (
                        chunk[country_col]
                        .astype(str)
                        .str.upper()
                        .isin(["DE", "DEU"])
                    )

                    # Zeitraum 2018-2023 filtern (falls Spalte vorhanden)
                    if date_col in chunk.columns:
                        dates = pd.to_datetime(chunk[date_col], errors="coerce")
                        mask_date = dates.dt.year.between(2018, 2023)
                    else:
                        mask_date = pd.Series(True, index=chunk.index)

                    filtered = chunk[mask_cpv & mask_country & mask_date]
                    if len(filtered) > 0:
                        all_filtered.append(filtered)

    if not all_filtered:
        print("FEHLER: Keine Records nach Filterung gefunden!")
        print("Pruefen Sie die Spaltennamen mit --explore")
        sys.exit(1)

    df = pd.concat(all_filtered, ignore_index=True)
    print("\n=== Ergebnis ===")
    print(f"Rohdaten gesamt: {total_raw:,}")
    print(f"Nach Filterung (CPV 45, DE, 2018-2023): {len(df):,}")
    print(f"Filterrate: {len(df) / total_raw * 100:.2f}%")

    # Speichern
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUTPUT_FILE, index=False)
    print(f"\nGespeichert: {OUTPUT_FILE}")

    # Checksums berechnen und speichern
    zip_hash = compute_sha256(zip_path)
    save_checksum(zip_path, zip_hash)
    parquet_hash = compute_sha256(OUTPUT_FILE)
    save_checksum(OUTPUT_FILE, parquet_hash)

    print("\nSHA-256:")
    print(f"  ZIP:     {zip_hash}")
    print(f"  Parquet: {parquet_hash}")
    print(f"Checksums gespeichert in {CHECKSUMS_FILE}")

    # Uebersicht der Spalten im gefilterten Datensatz
    print(f"\n=== Spalten im gefilterten Datensatz ({len(df.columns)}) ===")
    for col in sorted(df.columns):
        non_null = df[col].notna().sum()
        null_pct = (1 - non_null / len(df)) * 100
        print(f"  {col}: {non_null:,}/{len(df):,} non-null ({null_pct:.1f}% null)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="TED-CSV aus ZIP filtern (CPV 45, DE, 2018-2023)"
    )
    parser.add_argument("--explore", type=Path, help="ZIP-Struktur erkunden")
    parser.add_argument(
        "--process", type=Path, help="ZIP filtern und als Parquet speichern"
    )
    parser.add_argument("--cpv-col", default="CPV", help="Name der CPV-Spalte")
    parser.add_argument(
        "--country-col",
        default="ISO_COUNTRY_CODE",
        help="Name der Laender-Spalte",
    )
    parser.add_argument(
        "--date-col", default="DT_DISPATCH", help="Name der Datums-Spalte"
    )
    args = parser.parse_args()

    if args.explore:
        explore_zip(args.explore)
    elif args.process:
        process_zip(args.process, args.cpv_col, args.country_col, args.date_col)
    else:
        parser.print_help()
