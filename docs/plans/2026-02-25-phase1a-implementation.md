# Phase 1a: Schwellenwert-Bunching-Analyse — Implementierungsplan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** TED-Daten herunterladen, validieren und eine Bunching-Analyse um EU-Schwellenwerte fuer deutsche Bauauftraege (CPV 45, 2018-2023) durchfuehren.

**Architecture:** CSV-Bulk-Download von data.europa.eu → Pandas-basierte Filterung/Validierung mit Pydantic-Schemas → Kleven/Waseem Bunching-Estimator in Jupyter Notebook → Ergebnis-Report als Markdown.

**Tech Stack:** Python 3.14, pandas 2.3, scipy 1.17, matplotlib 3.10, pydantic 2.12, pytest

---

## Abhaengigkeiten zwischen Tasks

```
Task 1 (pytest Setup)
    ↓
Task 2 (Pydantic Schema) → Task 3 (Validierung) → Task 4 (TED Download + Filter)
                                                        ↓
                                                   Task 5 (Bunching-Analyse Notebook)
                                                        ↓
                                                   Task 6 (Report + Gate G1a)
```

---

### Task 1: Projekt-Testinfrastruktur einrichten

**Files:**
- Create: `tests/__init__.py`
- Create: `tests/utils/__init__.py`
- Create: `scripts/__init__.py`
- Create: `scripts/utils/__init__.py`
- Create: `pyproject.toml`

**Step 1: pyproject.toml mit pytest-Config erstellen**

```toml
[project]
name = "osint-vergabe"
version = "0.1.0"
requires-python = ">=3.11"

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]

[tool.ruff]
line-length = 99
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "W"]

[tool.black]
line-length = 99
target-version = ["py311"]
```

**Step 2: Package-Init-Dateien erstellen**

Leere `__init__.py` in:
- `tests/`
- `tests/utils/`
- `scripts/`
- `scripts/utils/`

**Step 3: Verifizieren dass pytest laeuft**

Run: `python -m pytest --collect-only`
Expected: "no tests ran" (aber kein Error)

**Step 4: Commit**

```bash
git add pyproject.toml tests/ scripts/__init__.py scripts/utils/__init__.py
git commit -m "chore: add pytest config and package structure"
```

---

### Task 2: Pydantic-Schema fuer TED-Records

**Files:**
- Create: `scripts/utils/schemas.py`
- Create: `tests/utils/test_schemas.py`

**Step 1: Failing Test schreiben**

```python
# tests/utils/test_schemas.py
"""Tests fuer TED-Record Schema-Validierung."""
import pytest
from datetime import date
from scripts.utils.schemas import TedRecord


class TestTedRecordValid:
    """Gueltige Records muessen akzeptiert werden."""

    def test_minimal_valid_record(self):
        """Minimaler gueltiger Record mit Pflichtfeldern."""
        record = TedRecord(
            notice_id="2020-OJS-123-456789",
            publication_date=date(2020, 6, 15),
            cpv_code="45210000",
            country_code="DE",
            notice_type="CAN",
            procedure_type="open",
        )
        assert record.notice_id == "2020-OJS-123-456789"
        assert record.cpv_code.startswith("45")

    def test_full_record_with_values(self):
        """Record mit allen optionalen Wertfeldern."""
        record = TedRecord(
            notice_id="2021-OJS-050-111222",
            publication_date=date(2021, 3, 12),
            cpv_code="45233120",
            country_code="DE",
            notice_type="CAN",
            procedure_type="restricted",
            estimated_value=5400000.0,
            award_value=5200000.0,
            award_date=date(2021, 7, 1),
            num_bids=3,
            buyer_name="Stadt Beispielhausen",
            buyer_id="DE-12345",
            supplier_name="Bau GmbH",
            supplier_id="DE-67890",
            submission_deadline=date(2021, 5, 1),
        )
        assert record.estimated_value == 5400000.0
        assert record.num_bids == 3


class TestTedRecordInvalid:
    """Ungueltige Records muessen abgelehnt werden."""

    def test_missing_notice_id(self):
        """Record ohne notice_id ist ungueltig."""
        with pytest.raises(Exception):
            TedRecord(
                notice_id=None,
                publication_date=date(2020, 6, 15),
                cpv_code="45210000",
                country_code="DE",
                notice_type="CAN",
                procedure_type="open",
            )

    def test_non_cpv45_rejected(self):
        """CPV-Code der nicht mit 45 beginnt ist ungueltig."""
        with pytest.raises(Exception):
            TedRecord(
                notice_id="2020-OJS-123-456789",
                publication_date=date(2020, 6, 15),
                cpv_code="71000000",
                country_code="DE",
                notice_type="CAN",
                procedure_type="open",
            )

    def test_non_de_rejected(self):
        """Nicht-DE Laendercode ist ungueltig."""
        with pytest.raises(Exception):
            TedRecord(
                notice_id="2020-OJS-123-456789",
                publication_date=date(2020, 6, 15),
                cpv_code="45210000",
                country_code="FR",
                notice_type="CAN",
                procedure_type="open",
            )

    def test_negative_value_rejected(self):
        """Negative Auftragswerte sind ungueltig."""
        with pytest.raises(Exception):
            TedRecord(
                notice_id="2020-OJS-123-456789",
                publication_date=date(2020, 6, 15),
                cpv_code="45210000",
                country_code="DE",
                notice_type="CAN",
                procedure_type="open",
                estimated_value=-100000.0,
            )

    def test_zero_value_rejected(self):
        """Null-Auftragswert ist ungueltig."""
        with pytest.raises(Exception):
            TedRecord(
                notice_id="2020-OJS-123-456789",
                publication_date=date(2020, 6, 15),
                cpv_code="45210000",
                country_code="DE",
                notice_type="CAN",
                procedure_type="open",
                estimated_value=0.0,
            )


class TestTedRecordThresholdPeriod:
    """Schwellenwert-Zuordnung nach Periode."""

    def test_period_2018_2019(self):
        record = TedRecord(
            notice_id="2019-OJS-100-000001",
            publication_date=date(2019, 3, 1),
            cpv_code="45000000",
            country_code="DE",
            notice_type="CAN",
            procedure_type="open",
            estimated_value=5500000.0,
        )
        assert record.threshold_period == "2018-2019"
        assert record.threshold_eur == 5548000

    def test_period_2020_2021(self):
        record = TedRecord(
            notice_id="2020-OJS-200-000002",
            publication_date=date(2020, 6, 1),
            cpv_code="45000000",
            country_code="DE",
            notice_type="CAN",
            procedure_type="open",
            estimated_value=5400000.0,
        )
        assert record.threshold_period == "2020-2021"
        assert record.threshold_eur == 5350000

    def test_period_2022_2023(self):
        record = TedRecord(
            notice_id="2023-OJS-050-000003",
            publication_date=date(2023, 2, 1),
            cpv_code="45000000",
            country_code="DE",
            notice_type="CAN",
            procedure_type="open",
            estimated_value=5400000.0,
        )
        assert record.threshold_period == "2022-2023"
        assert record.threshold_eur == 5382000

    def test_normalized_ratio(self):
        """ratio = value / threshold_in_period."""
        record = TedRecord(
            notice_id="2020-OJS-100-000004",
            publication_date=date(2020, 6, 1),
            cpv_code="45000000",
            country_code="DE",
            notice_type="CAN",
            procedure_type="open",
            estimated_value=5350000.0,
        )
        assert record.value_threshold_ratio == pytest.approx(1.0, abs=0.001)
```

**Step 2: Test ausfuehren — muss fehlschlagen**

Run: `python -m pytest tests/utils/test_schemas.py -v`
Expected: FAIL (ImportError: cannot import 'TedRecord')

**Step 3: Schema implementieren**

```python
# scripts/utils/schemas.py
"""Pydantic-Schemas fuer TED-Vergaberecords (CPV 45, DE)."""
from datetime import date
from typing import Optional

from pydantic import BaseModel, field_validator, computed_field

# EU-Schwellenwerte Bauleistungen — aus config/scoring_v1.yaml
THRESHOLD_HISTORY = {
    "2018-2019": 5548000,
    "2020-2021": 5350000,
    "2022-2023": 5382000,
}


def get_threshold_period(pub_date: date) -> str:
    """Bestimmt die Schwellenwert-Periode anhand des Publikationsdatums."""
    year = pub_date.year
    if year in (2018, 2019):
        return "2018-2019"
    elif year in (2020, 2021):
        return "2020-2021"
    elif year in (2022, 2023):
        return "2022-2023"
    raise ValueError(f"Publikationsjahr {year} liegt ausserhalb des Analysezeitraums 2018-2023")


class TedRecord(BaseModel):
    """Ein TED-Vergaberecord fuer CPV 45 (Bauarbeiten), Deutschland."""

    # Pflichtfelder
    notice_id: str
    publication_date: date
    cpv_code: str
    country_code: str
    notice_type: str
    procedure_type: str

    # Optionale Wertfelder
    estimated_value: Optional[float] = None
    award_value: Optional[float] = None
    award_date: Optional[date] = None
    num_bids: Optional[int] = None
    submission_deadline: Optional[date] = None

    # Optionale Organisations-Felder
    buyer_name: Optional[str] = None
    buyer_id: Optional[str] = None
    supplier_name: Optional[str] = None
    supplier_id: Optional[str] = None

    # Datenquelle (Lizenz-Tracking)
    data_source: str = "ted_csv"

    @field_validator("cpv_code")
    @classmethod
    def cpv_must_be_45(cls, v: str) -> str:
        if not v.startswith("45"):
            raise ValueError(f"CPV-Code muss mit '45' beginnen, ist aber '{v}'")
        return v

    @field_validator("country_code")
    @classmethod
    def country_must_be_de(cls, v: str) -> str:
        if v.upper() not in ("DE", "DEU"):
            raise ValueError(f"Laendercode muss DE/DEU sein, ist aber '{v}'")
        return v.upper()

    @field_validator("estimated_value", "award_value")
    @classmethod
    def value_must_be_positive(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v <= 0:
            raise ValueError(f"Auftragswert muss positiv sein, ist aber {v}")
        return v

    @computed_field
    @property
    def threshold_period(self) -> str:
        """Schwellenwert-Periode basierend auf Publikationsdatum."""
        return get_threshold_period(self.publication_date)

    @computed_field
    @property
    def threshold_eur(self) -> int:
        """EU-Schwellenwert der zugehoerigen Periode in EUR."""
        return THRESHOLD_HISTORY[self.threshold_period]

    @computed_field
    @property
    def value_threshold_ratio(self) -> Optional[float]:
        """Normalisierter Wert: estimated_value / Schwellenwert der Periode."""
        if self.estimated_value is None:
            return None
        return self.estimated_value / self.threshold_eur
```

**Step 4: Tests ausfuehren — muessen gruen sein**

Run: `python -m pytest tests/utils/test_schemas.py -v`
Expected: ALL PASSED

**Step 5: Commit**

```bash
git add scripts/utils/schemas.py tests/utils/test_schemas.py
git commit -m "feat: add Pydantic schema for TED records with threshold periods"
```

---

### Task 3: Plausibilitaets-Validierung (validate_tender)

**Files:**
- Create: `scripts/utils/validate_tender.py`
- Create: `tests/utils/test_validate_tender.py`

**Step 1: Failing Tests schreiben**

```python
# tests/utils/test_validate_tender.py
"""Tests fuer Tender-Plausibilitaetspruefungen."""
import pytest
import pandas as pd
from datetime import date
from scripts.utils.validate_tender import validate_tender_df, ValidationResult


class TestValidateTenderDf:
    """Tests fuer DataFrame-Validierung."""

    def _make_df(self, overrides=None):
        """Erzeugt einen minimalen gueltigen DataFrame."""
        base = {
            "notice_id": ["2020-OJS-123-456789"],
            "publication_date": [date(2020, 6, 15)],
            "cpv_code": ["45210000"],
            "country_code": ["DE"],
            "notice_type": ["CAN"],
            "procedure_type": ["open"],
            "estimated_value": [5500000.0],
            "award_value": [5200000.0],
        }
        if overrides:
            base.update(overrides)
        return pd.DataFrame(base)

    def test_valid_df_passes(self):
        """Gueltiger DataFrame besteht Validierung."""
        df = self._make_df()
        result = validate_tender_df(df)
        assert result.is_valid
        assert result.invalid_count == 0

    def test_missing_notice_id_flagged(self):
        """Fehlende notice_id wird als Fehler gezaehlt."""
        df = self._make_df({"notice_id": [None]})
        result = validate_tender_df(df)
        assert result.invalid_count > 0

    def test_negative_value_flagged(self):
        """Negativer estimated_value wird gemeldet."""
        df = self._make_df({"estimated_value": [-100000.0]})
        result = validate_tender_df(df)
        assert result.invalid_count > 0

    def test_award_before_publication_flagged(self):
        """award_date vor publication_date ist ein Fehler."""
        df = self._make_df({
            "award_date": [date(2019, 1, 1)],
            "publication_date": [date(2020, 6, 15)],
        })
        result = validate_tender_df(df)
        assert result.invalid_count > 0

    def test_abort_on_high_invalid_rate(self):
        """Mehr als 5% ungueltige Records erzeugt Warnung."""
        # 2 von 3 Records ungueltig = 66%
        df = pd.DataFrame({
            "notice_id": ["valid-1", None, None],
            "publication_date": [date(2020, 6, 15)] * 3,
            "cpv_code": ["45210000"] * 3,
            "country_code": ["DE"] * 3,
            "notice_type": ["CAN"] * 3,
            "procedure_type": ["open"] * 3,
            "estimated_value": [5500000.0, None, None],
            "award_value": [None, None, None],
        })
        result = validate_tender_df(df)
        assert result.abort_recommended

    def test_null_report_generated(self):
        """Null-Report zaehlt fehlende Werte pro Feld."""
        df = self._make_df({
            "estimated_value": [None],
            "num_bids": [None],
        })
        result = validate_tender_df(df)
        assert "estimated_value" in result.null_report
        assert result.null_report["estimated_value"] == 1.0  # 100% null
```

**Step 2: Tests ausfuehren — muessen fehlschlagen**

Run: `python -m pytest tests/utils/test_validate_tender.py -v`
Expected: FAIL (ImportError)

**Step 3: Validierung implementieren**

```python
# scripts/utils/validate_tender.py
"""Plausibilitaetspruefungen fuer TED-Vergaberecords."""
from dataclasses import dataclass, field

import pandas as pd


# Felder die niemals null sein duerfen
REQUIRED_FIELDS = ["notice_id", "publication_date", "cpv_code", "country_code"]

# Felder fuer Null-Report (wie oft fehlen sie?)
TRACKED_FIELDS = [
    "notice_id", "publication_date", "cpv_code", "country_code",
    "notice_type", "procedure_type", "estimated_value", "award_value",
    "award_date", "num_bids", "submission_deadline",
    "buyer_name", "buyer_id", "supplier_name", "supplier_id",
]

# Schwellenwert fuer Abbruch-Empfehlung
ABORT_THRESHOLD = 0.05


@dataclass
class ValidationResult:
    """Ergebnis der DataFrame-Validierung."""

    total_count: int = 0
    invalid_count: int = 0
    errors: list[str] = field(default_factory=list)
    null_report: dict[str, float] = field(default_factory=dict)

    @property
    def is_valid(self) -> bool:
        return self.invalid_count == 0

    @property
    def invalid_rate(self) -> float:
        if self.total_count == 0:
            return 0.0
        return self.invalid_count / self.total_count

    @property
    def abort_recommended(self) -> bool:
        return self.invalid_rate > ABORT_THRESHOLD


def validate_tender_df(df: pd.DataFrame) -> ValidationResult:
    """Validiert einen DataFrame mit TED-Records.

    Prueft: Pflichtfelder, Wertebereich, zeitliche Konsistenz.
    Erzeugt Null-Report fuer alle getrackten Felder.
    """
    result = ValidationResult(total_count=len(df))
    invalid_mask = pd.Series(False, index=df.index)

    # Pflichtfelder pruefen
    for field_name in REQUIRED_FIELDS:
        if field_name in df.columns:
            nulls = df[field_name].isna()
            if nulls.any():
                count = nulls.sum()
                result.errors.append(f"{field_name}: {count} fehlende Werte")
                invalid_mask = invalid_mask | nulls

    # Negative/Null-Werte pruefen
    for value_field in ["estimated_value", "award_value"]:
        if value_field in df.columns:
            bad_values = df[value_field].notna() & (df[value_field] <= 0)
            if bad_values.any():
                count = bad_values.sum()
                result.errors.append(f"{value_field}: {count} nicht-positive Werte")
                invalid_mask = invalid_mask | bad_values

    # Zeitliche Konsistenz: award_date nach publication_date
    if "award_date" in df.columns and "publication_date" in df.columns:
        both_present = df["award_date"].notna() & df["publication_date"].notna()
        if both_present.any():
            date_check = df.loc[both_present]
            bad_dates = pd.to_datetime(date_check["award_date"]) < pd.to_datetime(
                date_check["publication_date"]
            )
            if bad_dates.any():
                count = bad_dates.sum()
                result.errors.append(
                    f"award_date vor publication_date: {count} Records"
                )
                invalid_mask.loc[bad_dates[bad_dates].index] = True

    result.invalid_count = int(invalid_mask.sum())

    # Null-Report: Anteil fehlender Werte pro Feld
    for field_name in TRACKED_FIELDS:
        if field_name in df.columns:
            null_rate = df[field_name].isna().mean()
            result.null_report[field_name] = round(null_rate, 4)
        else:
            result.null_report[field_name] = 1.0  # Feld fehlt komplett

    return result
```

**Step 4: Tests ausfuehren — muessen gruen sein**

Run: `python -m pytest tests/utils/test_validate_tender.py -v`
Expected: ALL PASSED

**Step 5: Commit**

```bash
git add scripts/utils/validate_tender.py tests/utils/test_validate_tender.py
git commit -m "feat: add tender validation with null report and abort threshold"
```

---

### Task 4: TED CSV herunterladen, filtern und hashen

**Files:**
- Create: `scripts/etl/download_ted_csv.py`
- Modify: `data/checksums.sha256` (erstellen)
- Output: `data/raw/ted_cpv45_de_2018_2023.parquet`

**Kontext:** TED-CSV-Bulk-Daten sind auf data.europa.eu verfuegbar. Die Dateien
sind gross (mehrere GB). Wir laden die CSV herunter, filtern auf CPV 45 + DE +
2018-2023, und speichern als Parquet.

**Step 1: Download-Script schreiben**

Das Script muss:
1. TED CSV von data.europa.eu herunterladen (oder lokale Datei verwenden)
2. Nach CPV 45, DE, 2018-2023 filtern
3. Relevante Spalten selektieren und umbenennen
4. Als Parquet speichern
5. SHA-256 Hash berechnen

**WICHTIG:** Die TED-CSV-Struktur muss zuerst explorativ geprueft werden,
da die Spaltennamen sich je nach Download-Quelle unterscheiden koennen.
Deshalb: Erst 1000 Zeilen laden, Spaltennamen inspizieren, dann Script anpassen.

```python
# scripts/etl/download_ted_csv.py
"""TED-CSV herunterladen, filtern (CPV 45, DE, 2018-2023) und als Parquet speichern.

Verwendung:
    python scripts/etl/download_ted_csv.py --input data/raw/ted_can_2018-2023.csv
    python scripts/etl/download_ted_csv.py --explore data/raw/ted_can_2018-2023.csv
"""
import argparse
import hashlib
import sys
from pathlib import Path

import pandas as pd
from tqdm import tqdm


# Pfade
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
    line = f"{hash_value}  {filepath.name}\n"
    existing_lines = []
    if CHECKSUMS_FILE.exists():
        existing_lines = [
            l for l in CHECKSUMS_FILE.read_text().splitlines()
            if not l.endswith(f"  {filepath.name}")
        ]
    existing_lines.append(line.strip())
    CHECKSUMS_FILE.write_text("\n".join(existing_lines) + "\n")


def explore_csv(csv_path: Path) -> None:
    """Zeigt Spaltenstruktur und erste Zeilen der CSV."""
    print(f"Lade erste 1000 Zeilen von {csv_path}...")
    df = pd.read_csv(csv_path, nrows=1000, low_memory=False)
    print(f"\nSpalten ({len(df.columns)}):")
    for col in sorted(df.columns):
        non_null = df[col].notna().sum()
        print(f"  {col}: {non_null}/1000 non-null, dtype={df[col].dtype}")
    print(f"\nErste 3 Zeilen:")
    print(df.head(3).to_string())


def filter_and_save(csv_path: Path, cpv_col: str, country_col: str,
                    date_col: str, chunksize: int = 50000) -> None:
    """Filtert TED-CSV und speichert als Parquet.

    Spaltenamen muessen nach explore_csv angepasst werden!
    """
    print(f"Filtere {csv_path} (CPV 45, DE, 2018-2023)...")
    filtered_chunks = []

    for chunk in tqdm(pd.read_csv(csv_path, chunksize=chunksize, low_memory=False)):
        # CPV 45 filtern
        if cpv_col in chunk.columns:
            mask_cpv = chunk[cpv_col].astype(str).str.startswith("45")
        else:
            print(f"WARNUNG: Spalte '{cpv_col}' nicht gefunden!")
            continue

        # Land DE filtern
        if country_col in chunk.columns:
            mask_country = chunk[country_col].astype(str).str.upper().isin(["DE", "DEU"])
        else:
            print(f"WARNUNG: Spalte '{country_col}' nicht gefunden!")
            continue

        # Zeitraum 2018-2023 filtern
        if date_col in chunk.columns:
            dates = pd.to_datetime(chunk[date_col], errors="coerce")
            mask_date = (dates.dt.year >= 2018) & (dates.dt.year <= 2023)
        else:
            print(f"WARNUNG: Spalte '{date_col}' nicht gefunden!")
            continue

        filtered = chunk[mask_cpv & mask_country & mask_date]
        if len(filtered) > 0:
            filtered_chunks.append(filtered)

    if not filtered_chunks:
        print("FEHLER: Keine Records nach Filterung gefunden!")
        sys.exit(1)

    df = pd.concat(filtered_chunks, ignore_index=True)
    print(f"\nGefiltert: {len(df)} Records")
    print(f"Speichere als {OUTPUT_FILE}...")
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUTPUT_FILE, index=False)

    # SHA-256 Hash
    hash_value = compute_sha256(OUTPUT_FILE)
    save_checksum(OUTPUT_FILE, hash_value)
    print(f"SHA-256: {hash_value}")
    print(f"Checksum gespeichert in {CHECKSUMS_FILE}")

    # Zusammenfassung
    print(f"\n--- Zusammenfassung ---")
    print(f"Records: {len(df)}")
    print(f"Zeitraum: {df[date_col].min()} bis {df[date_col].max()}")
    print(f"Spalten: {len(df.columns)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="TED-CSV filtern (CPV 45, DE)")
    parser.add_argument("--input", type=Path, help="Pfad zur TED-CSV-Datei")
    parser.add_argument("--explore", type=Path, help="CSV-Struktur erkunden")
    parser.add_argument("--cpv-col", default="CPV", help="Name der CPV-Spalte")
    parser.add_argument("--country-col", default="ISO_COUNTRY_CODE",
                        help="Name der Laender-Spalte")
    parser.add_argument("--date-col", default="DT_DISPATCH",
                        help="Name der Datums-Spalte")
    args = parser.parse_args()

    if args.explore:
        explore_csv(args.explore)
    elif args.input:
        filter_and_save(args.input, args.cpv_col, args.country_col, args.date_col)
    else:
        parser.print_help()
```

**Step 2: Manueller Schritt — TED-CSV herunterladen**

Der Benutzer muss die TED-CSV-Datei(en) von data.europa.eu herunterladen.
URL: https://data.europa.eu/data/datasets/ted-csv

1. Contract Award Notices (CAN) fuer 2018-2023 herunterladen
2. Dateien in `data/raw/` ablegen

**Step 3: CSV-Struktur erkunden**

Run: `python scripts/etl/download_ted_csv.py --explore data/raw/<dateiname>.csv`
Expected: Spaltennamen und Datentypen werden angezeigt. CPV-, Laender- und Datums-Spalte identifizieren.

**Step 4: Filtern und speichern**

Run: `python scripts/etl/download_ted_csv.py --input data/raw/<dateiname>.csv --cpv-col <NAME> --country-col <NAME> --date-col <NAME>`
Expected: Parquet-Datei in data/raw/ + Checksum in data/checksums.sha256

**Step 5: Vorab-Zaehlung (Go/No-Go)**

```python
# In Python-REPL oder Notebook:
import pandas as pd
df = pd.read_parquet("data/raw/ted_cpv45_de_2018_2023.parquet")
print(f"Gesamt: {len(df)}")
# Zaehlung im ±30%-Fenster pro Periode (Details in Task 5)
```

**Step 6: Commit**

```bash
git add scripts/etl/download_ted_csv.py data/checksums.sha256
git commit -m "feat: add TED CSV download and filter script with checksums"
```

**HINWEIS:** `data/raw/*.parquet` und `data/raw/*.csv` sind in .gitignore und
werden NICHT committed. Nur das Script und die Checksums kommen in Git.

---

### Task 5: Bunching-Analyse Notebook

**Files:**
- Create: `notebooks/01_schwellenwert_bunching.ipynb`

**Kontext:** Dies ist das Kern-Deliverable von Phase 1a. Das Notebook implementiert
den Kleven/Waseem (2013) Bunching-Estimator und fuehrt alle vorab festgelegten
Robustheitspruefungen durch.

**Step 1: Notebook erstellen mit folgenden Zellen**

Das Notebook hat diese Struktur:

1. **Setup & Imports** — Libraries laden, Pfade definieren, Random Seed setzen (42)
2. **Daten laden** — Parquet laden, Grundstatistiken
3. **Schema-Validierung** — validate_tender_df() ausfuehren, Null-Report
4. **Schwellenwert-Zuordnung** — Perioden zuweisen, Normalisierung (ratio)
5. **Deskriptive Statistik** — Verteilungen, Zeitreihen, Verfahrensarten
6. **Bunching-Analyse** — Kleven/Waseem Estimator pro Periode
7. **Sensitivitaetsanalysen** — Bandbreiten, MwSt., Wertfeld, Polynom-Grad
8. **Visualisierungen** — Density Plots, Histogramme, Sensitivitaets-Matrix
9. **Zusammenfassung** — Ergebnisse, Go/No-Go-Pruefung

**Bunching-Estimator-Implementierung (Kern):**

```python
def bunching_estimator(
    values: pd.Series,
    threshold: float,
    lower_bound: float,
    upper_bound: float,
    excluded_lower: float,
    excluded_upper: float,
    bin_width: float = 50000,
    poly_degree: int = 7,
    n_bootstrap: int = 1000,
    random_seed: int = 42,
) -> dict:
    """Kleven/Waseem (2013) Bunching-Estimator.

    Schaetzt kontrafaktische Verteilung durch Polynom-Fit
    unter Ausschluss des Bunching-Bereichs. Berechnet Excess Mass
    und Bootstrap-Konfidenzintervalle.

    Args:
        values: Auftragswerte (EUR oder normalisiert)
        threshold: Schwellenwert
        lower_bound: Untere Fenstergrenze
        upper_bound: Obere Fenstergrenze
        excluded_lower: Untere Grenze des Bunching-Bereichs
        excluded_upper: Obere Grenze des Bunching-Bereichs
        bin_width: Bin-Breite fuer Histogramm
        poly_degree: Polynomgrad fuer kontrafaktische Schaetzung
        n_bootstrap: Anzahl Bootstrap-Iterationen
        random_seed: Seed fuer Reproduzierbarkeit

    Returns:
        Dict mit excess_mass, se, ci_lower, ci_upper, p_value,
        bins, observed_counts, counterfactual_counts
    """
    import numpy as np
    from scipy import stats

    rng = np.random.default_rng(random_seed)

    # Fenster anwenden
    windowed = values[(values >= lower_bound) & (values <= upper_bound)]

    # Histogramm
    bins = np.arange(lower_bound, upper_bound + bin_width, bin_width)
    counts, bin_edges = np.histogram(windowed, bins=bins)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2

    # Bunching-Bereich maskieren
    excluded_mask = (bin_centers >= excluded_lower) & (bin_centers <= excluded_upper)
    included_mask = ~excluded_mask

    if included_mask.sum() < poly_degree + 1:
        return {"error": "Zu wenige Bins ausserhalb des Bunching-Bereichs"}

    # Kontrafaktische Verteilung: Polynom-Fit auf nicht-excludierte Bins
    coeffs = np.polyfit(bin_centers[included_mask], counts[included_mask], poly_degree)
    counterfactual = np.polyval(coeffs, bin_centers)
    counterfactual = np.maximum(counterfactual, 0)  # Keine negativen Counts

    # Excess Mass
    excess = counts[excluded_mask].sum() - counterfactual[excluded_mask].sum()
    counterfactual_total = counterfactual[excluded_mask].sum()
    excess_mass_ratio = excess / counterfactual_total if counterfactual_total > 0 else 0

    # Bootstrap fuer Standardfehler
    bootstrap_excess = []
    for _ in range(n_bootstrap):
        sample = rng.choice(windowed, size=len(windowed), replace=True)
        boot_counts, _ = np.histogram(sample, bins=bins)
        boot_coeffs = np.polyfit(
            bin_centers[included_mask], boot_counts[included_mask], poly_degree
        )
        boot_cf = np.polyval(boot_coeffs, bin_centers)
        boot_cf = np.maximum(boot_cf, 0)
        boot_excess = boot_counts[excluded_mask].sum() - boot_cf[excluded_mask].sum()
        boot_cf_total = boot_cf[excluded_mask].sum()
        if boot_cf_total > 0:
            bootstrap_excess.append(boot_excess / boot_cf_total)

    bootstrap_excess = np.array(bootstrap_excess)
    se = np.std(bootstrap_excess)
    ci_lower = np.percentile(bootstrap_excess, 2.5)
    ci_upper = np.percentile(bootstrap_excess, 97.5)

    # p-Wert (H0: excess_mass_ratio = 0)
    if se > 0:
        z_stat = excess_mass_ratio / se
        p_value = 2 * (1 - stats.norm.cdf(abs(z_stat)))
    else:
        p_value = 1.0

    return {
        "excess_mass_ratio": excess_mass_ratio,
        "excess_count": excess,
        "se": se,
        "ci_lower": ci_lower,
        "ci_upper": ci_upper,
        "p_value": p_value,
        "n_window": len(windowed),
        "n_bunching_region": int(counts[excluded_mask].sum()),
        "bins": bin_centers,
        "observed_counts": counts,
        "counterfactual_counts": counterfactual,
        "excluded_mask": excluded_mask,
    }
```

**Step 2: Notebook von oben nach unten ausfuehren**

Run: Jupyter Notebook starten, "Restart Kernel & Run All"
Expected: Alle Zellen laufen fehlerfrei durch. Plots werden generiert.

**Step 3: Go/No-Go pruefen**

- ≥300 Records im Analysefenster pro Periode?
- ≥2 von 3 Robustheitspruefungen konsistent?

**Step 4: Commit**

```bash
git add notebooks/01_schwellenwert_bunching.ipynb
git commit -m "feat: add threshold bunching analysis notebook (Kleven/Waseem)"
```

---

### Task 6: Ergebnis-Report + Gate G1a

**Files:**
- Create: `docs/deliverables/schwellenwert-bunching-report.md`

**Step 1: Report schreiben basierend auf Notebook-Ergebnissen**

Der Report muss enthalten:
- Zusammenfassung der Ergebnisse (1-2 Absaetze)
- Datenuebersicht (Record-Counts, Coverage, Perioden)
- Bunching-Ergebnisse pro Periode (Excess Mass, p-Wert, CI)
- Sensitivitaetsanalysen (Tabelle)
- Visualisierungen (eingebettet oder referenziert)
- Limitationen (aus Pre-Analysis-Plan)
- Go/No-Go-Bewertung Gate G1a
- Pflicht-Disclaimer

**ANONYMISIERUNG:** Keine Vergabestellen- oder Firmennamen!

**Disclaimer-Template:**
```
DISCLAIMER: Die hier dargestellten Ergebnisse sind statistische Muster in
aggregierten Vergabedaten. Sie stellen keine Tatsachenbehauptungen ueber
individuelles Fehlverhalten dar. Statistische Auffaelligkeiten koennen
vielfaeltige Ursachen haben und sind nicht mit Integritaetsverletzungen
gleichzusetzen. Die Methodik und ihre Limitationen sind vollstaendig
dokumentiert.
```

**Step 2: Gate G1a formell pruefen**

| Kriterium | Ergebnis | Bestanden? |
|-----------|----------|-----------|
| ≥300 Records im Analysefenster | ? | ? |
| Notebook laeuft durch | ? | ? |
| ≥2/3 Robustheitspruefungen konsistent | ? | ? |
| Pre-Analysis-Plan committet | Ja | Ja |

**Step 3: Commit**

```bash
git add docs/deliverables/schwellenwert-bunching-report.md
git commit -m "docs: add threshold bunching analysis report (Phase 1a)"
```

---

## Zusammenfassung der Deliverables

| # | Deliverable | Pfad |
|---|-------------|------|
| 1 | Pre-Analysis-Plan | `docs/deliverables/pre-analysis-plan-bunching.md` |
| 2 | Pydantic-Schema | `scripts/utils/schemas.py` |
| 3 | Schema-Tests | `tests/utils/test_schemas.py` |
| 4 | Validierung | `scripts/utils/validate_tender.py` |
| 5 | Validierungs-Tests | `tests/utils/test_validate_tender.py` |
| 6 | Download-Script | `scripts/etl/download_ted_csv.py` |
| 7 | Checksums | `data/checksums.sha256` |
| 8 | Bunching-Notebook | `notebooks/01_schwellenwert_bunching.ipynb` |
| 9 | Ergebnis-Report | `docs/deliverables/schwellenwert-bunching-report.md` |
| 10 | pyproject.toml | `pyproject.toml` |

## Manueller Schritt (Benutzer)

**Task 4, Step 2:** TED-CSV manuell von https://data.europa.eu/data/datasets/ted-csv
herunterladen und in `data/raw/` ablegen. Dies kann nicht automatisiert werden
(grosse Dateien, manueller Download).
