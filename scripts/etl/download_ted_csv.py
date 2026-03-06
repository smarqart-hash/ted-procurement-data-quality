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


def extract_csv_from_zip(zip_path: Path) -> Path:
    """Entpackt die CSV aus dem ZIP nach data/raw/ und gibt den Pfad zurueck."""
    csv_files = list_zip_contents(zip_path)
    if not csv_files:
        print("FEHLER: Keine CSV-Dateien im ZIP gefunden!")
        sys.exit(1)

    csv_name = csv_files[0]
    extract_path = RAW_DIR / csv_name

    if extract_path.exists():
        print(f"CSV bereits entpackt: {extract_path}")
        return extract_path

    print(f"Entpacke {csv_name} nach {RAW_DIR}...")
    with zipfile.ZipFile(zip_path) as zf:
        zf.extract(csv_name, RAW_DIR)
    print(f"Entpackt: {extract_path} ({extract_path.stat().st_size / 1e9:.1f} GB)")
    return extract_path


def extract_country_data(
    zip_path: Path,
    country_codes: list[str],
    cpv_prefix: str = "45",
    cpv_col: str = "CPV",
    country_col: str = "ISO_COUNTRY_CODE",
) -> dict[str, pd.DataFrame]:
    """Extrahiert Daten fuer mehrere Laender aus TED-Bulk-CSV.

    Args:
        zip_path: Pfad zur TED-ZIP-Datei
        country_codes: Liste von ISO-Laendercodes (z.B. ["FR", "IT", "ES"])
        cpv_prefix: CPV-Praefix-Filter (Standard: "45")
        cpv_col: Name der CPV-Spalte
        country_col: Name der Laender-Spalte

    Returns:
        dict country_code -> DataFrame
    """
    csv_path = extract_csv_from_zip(zip_path)

    # Laendercodes normalisieren
    codes_upper = [c.upper() for c in country_codes]
    result: dict[str, list[pd.DataFrame]] = {c: [] for c in codes_upper}
    total_raw = 0

    for chunk in tqdm(
        pd.read_csv(csv_path, chunksize=50000, low_memory=False, encoding="utf-8"),
        desc=f"Extrahiere {', '.join(codes_upper)}",
    ):
        total_raw += len(chunk)

        if cpv_col not in chunk.columns or country_col not in chunk.columns:
            continue

        mask_cpv = chunk[cpv_col].astype(str).str.startswith(cpv_prefix)

        if "YEAR" in chunk.columns:
            mask_date = chunk["YEAR"].between(2018, 2023)
        else:
            mask_date = pd.Series(True, index=chunk.index)

        for code in codes_upper:
            mask_country = chunk[country_col].astype(str).str.upper() == code
            filtered = chunk[mask_cpv & mask_country & mask_date]
            if len(filtered) > 0:
                result[code].append(filtered)

    country_dfs = {}
    for code in codes_upper:
        if result[code]:
            df = pd.concat(result[code], ignore_index=True)
            country_dfs[code] = df
            print(f"  {code}: {len(df):,} Records")
        else:
            country_dfs[code] = pd.DataFrame()
            print(f"  {code}: 0 Records")

    print(f"Rohdaten gesamt: {total_raw:,}")
    return country_dfs


def process_zip(
    zip_path: Path,
    cpv_col: str = "CPV",
    country_col: str = "ISO_COUNTRY_CODE",
    country_codes: list[str] | None = None,
) -> None:
    """Entpackt CSV, filtert chunkweise und speichert als Parquet.

    Args:
        zip_path: Pfad zur ZIP-Datei
        cpv_col: CPV-Spaltenname
        country_col: Laender-Spaltenname
        country_codes: Laendercodes (Standard: ["DE"])
    """
    if country_codes is None:
        country_codes = ["DE"]

    # Mehrere Laender extrahieren
    country_dfs = extract_country_data(
        zip_path, country_codes, cpv_prefix="45",
        cpv_col=cpv_col, country_col=country_col,
    )

    for code, df in country_dfs.items():
        if len(df) == 0:
            print(f"WARNUNG: Keine Records fuer {code} gefunden!")
            continue

        # Output-Pfad: DE bleibt kompatibel zum bestehenden Pfad
        if code == "DE":
            output = OUTPUT_FILE
        else:
            output = RAW_DIR / f"ted_cpv45_{code.lower()}_2018_2023.parquet"

        output.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(output, index=False)
        print(f"\nGespeichert: {output} ({len(df):,} Records)")

        # Checksums
        parquet_hash = compute_sha256(output)
        save_checksum(output, parquet_hash)
        print(f"SHA-256: {parquet_hash}")

    # ZIP-Checksum einmalig
    zip_hash = compute_sha256(zip_path)
    save_checksum(zip_path, zip_hash)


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
        "--countries",
        default="DE",
        help="Komma-getrennte Laendercodes (z.B. DE,FR,IT,ES)",
    )
    args = parser.parse_args()

    if args.explore:
        explore_zip(args.explore)
    elif args.process:
        codes = [c.strip() for c in args.countries.split(",")]
        process_zip(args.process, args.cpv_col, args.country_col, codes)
    else:
        parser.print_help()
