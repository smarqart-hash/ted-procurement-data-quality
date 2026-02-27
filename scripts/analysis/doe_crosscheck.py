"""DÖE Cross-Check: Platzhalter-Validierung und Feldabdeckung TED vs DÖE.

Vergleicht den TED-CSV-Datensatz mit dem Datenservice Öffentlicher Einkauf (DÖE),
um zu prüfen ob VALUE_EURO-Platzhalter auch in der deutschen Upstream-Quelle
vorhanden sind.

DÖE API: GET https://oeffentlichevergabe.de/api/notice-exports
  - pubMonth=YYYY-MM oder pubDay=YYYY-MM-DD
  - format=csv.zip (oder eforms.zip, ocds.zip)
  - Daten verfügbar ab ca. Oktober 2023 (eForms-Pflicht)
"""

from __future__ import annotations

import csv
import io
import logging
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import requests

logger = logging.getLogger(__name__)

DOE_BASE_URL = "https://oeffentlichevergabe.de/api/notice-exports"

# Platzhalter-Schwelle (konsistent mit scoring_v1.2.yaml)
PLACEHOLDER_THRESHOLD = 100.0


@dataclass
class DoeMonthData:
    """Geparste DÖE-CSV-Daten für einen Monat."""

    month: str
    notices: list[dict] = field(default_factory=list)
    notice_results: list[dict] = field(default_factory=list)
    classifications: list[dict] = field(default_factory=list)
    purposes: list[dict] = field(default_factory=list)
    tenders: list[dict] = field(default_factory=list)
    organisations: list[dict] = field(default_factory=list)


def download_doe_month(
    month: str,
    output_dir: Optional[Path] = None,
    timeout: int = 120,
) -> Path:
    """Lädt DÖE-CSV-Export für einen Monat herunter.

    Args:
        month: Format YYYY-MM
        output_dir: Zielverzeichnis (default: data/raw/doe/)
        timeout: HTTP-Timeout in Sekunden

    Returns:
        Pfad zur heruntergeladenen ZIP-Datei
    """
    if output_dir is None:
        output_dir = Path("data/raw/doe")
    output_dir.mkdir(parents=True, exist_ok=True)

    zip_path = output_dir / f"doe_{month}.csv.zip"
    if zip_path.exists():
        logger.info("Bereits vorhanden: %s", zip_path)
        return zip_path

    url = f"{DOE_BASE_URL}?pubMonth={month}&format=csv.zip"
    logger.info("Lade DÖE-Export: %s", url)
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()

    zip_path.write_bytes(response.content)
    logger.info("Gespeichert: %s (%d bytes)", zip_path, len(response.content))
    return zip_path


def parse_doe_zip(zip_path: Path, month: str) -> DoeMonthData:
    """Parst die relevanten CSVs aus einem DÖE-ZIP-Export.

    Args:
        zip_path: Pfad zur ZIP-Datei
        month: Monat (für Metadaten)

    Returns:
        DoeMonthData mit geparsten CSV-Inhalten
    """
    data = DoeMonthData(month=month)
    csv_mapping = {
        "notice.csv": "notices",
        "noticeResult.csv": "notice_results",
        "classification.csv": "classifications",
        "purpose.csv": "purposes",
        "tender.csv": "tenders",
        "organisation.csv": "organisations",
    }

    with zipfile.ZipFile(zip_path) as zf:
        for csv_name, attr_name in csv_mapping.items():
            if csv_name in zf.namelist():
                with zf.open(csv_name) as f:
                    reader = csv.DictReader(io.TextIOWrapper(f, "utf-8"))
                    setattr(data, attr_name, list(reader))

    logger.info(
        "Geparst %s: %d notices, %d results, %d classifications",
        month,
        len(data.notices),
        len(data.notice_results),
        len(data.classifications),
    )
    return data


def filter_cpv45_notices(data: DoeMonthData) -> set[str]:
    """Filtert Notice-IDs mit CPV-Code 45* (Bauarbeiten).

    Args:
        data: Geparste DÖE-Daten

    Returns:
        Set von noticeIdentifier mit CPV 45
    """
    return {
        row["noticeIdentifier"]
        for row in data.classifications
        if row.get("mainClassificationCode", "").startswith("45")
    }


@dataclass
class PlaceholderStats:
    """Platzhalter-Statistiken für einen DÖE-Monat."""

    month: str
    total_notices: int = 0
    cpv45_notices: int = 0
    results_with_value: int = 0
    results_null: int = 0
    placeholders: int = 0
    placeholder_values: list[float] = field(default_factory=list)

    @property
    def placeholder_rate_valid(self) -> float:
        """PH-Rate bezogen auf Records mit Wert."""
        if self.results_with_value == 0:
            return 0.0
        return self.placeholders / self.results_with_value

    @property
    def placeholder_rate_total(self) -> float:
        """PH-Rate bezogen auf alle Records (inkl. NULL)."""
        total = self.results_with_value + self.results_null
        if total == 0:
            return 0.0
        return self.placeholders / total

    @property
    def null_rate(self) -> float:
        """Anteil Records ohne Wertangabe."""
        total = self.results_with_value + self.results_null
        if total == 0:
            return 0.0
        return self.results_null / total


def compute_doe_placeholder_stats(
    data: DoeMonthData,
    cpv_filter: str = "45",
) -> PlaceholderStats:
    """Berechnet Platzhalter-Statistiken aus DÖE-Daten.

    Args:
        data: Geparste DÖE-Monatsdaten
        cpv_filter: CPV-Prefix zum Filtern (default "45" = Bauarbeiten)

    Returns:
        PlaceholderStats mit Auswertung
    """
    stats = PlaceholderStats(month=data.month)
    stats.total_notices = len(data.notices)

    # CPV-Filter anwenden
    cpv_notices = {
        row["noticeIdentifier"]
        for row in data.classifications
        if row.get("mainClassificationCode", "").startswith(cpv_filter)
    }
    stats.cpv45_notices = len(cpv_notices)

    # noticeResult auswerten (Vergabeergebnis-Werte)
    for row in data.notice_results:
        if row["noticeIdentifier"] not in cpv_notices:
            continue

        val_str = row.get("noticeValue", "").strip()
        if not val_str:
            stats.results_null += 1
            continue

        try:
            val = float(val_str)
        except (ValueError, TypeError):
            stats.results_null += 1
            continue

        stats.results_with_value += 1
        if val < PLACEHOLDER_THRESHOLD:
            stats.placeholders += 1
            stats.placeholder_values.append(val)

    return stats


@dataclass
class FieldCoverageStats:
    """Feldabdeckungs-Vergleich zwischen DÖE-Feldern und TED-Äquivalenten."""

    month: str
    n_cpv45: int = 0
    # DÖE-Felder und ihre Abdeckung (Anteil nicht-leer)
    coverage: dict[str, float] = field(default_factory=dict)


def compute_doe_field_coverage(
    data: DoeMonthData,
    cpv_filter: str = "45",
) -> FieldCoverageStats:
    """Berechnet Feldabdeckung für CPV-45-Notices in DÖE-Daten.

    Prüft die wichtigsten Felder, die im TED-Datensatz problematisch waren:
    - noticeValue (≙ VALUE_EURO)
    - estimatedValue (≙ AWARD_EST_VALUE_EURO)
    - receivedSubmissionsCount (≙ NUMBER_OFFERS)
    - organisationName als Buyer (≙ CAE_NAME)
    - winner organisationName (≙ WIN_NAME)

    Args:
        data: Geparste DÖE-Monatsdaten
        cpv_filter: CPV-Prefix

    Returns:
        FieldCoverageStats
    """
    cpv_notices = {
        row["noticeIdentifier"]
        for row in data.classifications
        if row.get("mainClassificationCode", "").startswith(cpv_filter)
    }

    stats = FieldCoverageStats(month=data.month, n_cpv45=len(cpv_notices))

    # noticeValue aus noticeResult
    result_ids = {
        row["noticeIdentifier"]
        for row in data.notice_results
        if row["noticeIdentifier"] in cpv_notices
    }
    has_value = sum(
        1
        for row in data.notice_results
        if row["noticeIdentifier"] in cpv_notices and row.get("noticeValue", "").strip()
    )
    if result_ids:
        stats.coverage["noticeValue"] = has_value / len(result_ids)
    else:
        stats.coverage["noticeValue"] = 0.0

    # estimatedValue aus purpose
    purpose_ids = {
        row["noticeIdentifier"]
        for row in data.purposes
        if row["noticeIdentifier"] in cpv_notices
    }
    has_est = sum(
        1
        for row in data.purposes
        if row["noticeIdentifier"] in cpv_notices
        and row.get("estimatedValue", "").strip()
    )
    if purpose_ids:
        stats.coverage["estimatedValue"] = has_est / len(purpose_ids)
    else:
        stats.coverage["estimatedValue"] = 0.0

    # Buyer (organisationRole == 'buyer')
    buyer_ids = {
        row["noticeIdentifier"]
        for row in data.organisations
        if row["noticeIdentifier"] in cpv_notices
        and row.get("organisationRole", "") == "buyer"
    }
    stats.coverage["buyerName"] = len(buyer_ids) / len(cpv_notices) if cpv_notices else 0.0

    # tenderValue aus tender
    tender_ids = {
        row["noticeIdentifier"]
        for row in data.tenders
        if row["noticeIdentifier"] in cpv_notices
    }
    has_tender_val = sum(
        1
        for row in data.tenders
        if row["noticeIdentifier"] in cpv_notices
        and row.get("tenderValue", "").strip()
    )
    if tender_ids:
        stats.coverage["tenderValue"] = has_tender_val / len(tender_ids)
    else:
        stats.coverage["tenderValue"] = 0.0

    return stats


def run_doe_crosscheck(
    months: list[str],
    output_dir: Optional[Path] = None,
    cpv_filter: str = "45",
) -> dict:
    """Führt den vollständigen DÖE-Cross-Check durch.

    Args:
        months: Liste von Monaten im Format YYYY-MM
        output_dir: Download-Verzeichnis
        cpv_filter: CPV-Prefix

    Returns:
        Dict mit placeholder_stats und field_coverage pro Monat
    """
    results = {"placeholder_stats": [], "field_coverage": []}

    for month in months:
        logger.info("Verarbeite Monat: %s", month)
        zip_path = download_doe_month(month, output_dir)
        data = parse_doe_zip(zip_path, month)

        ph_stats = compute_doe_placeholder_stats(data, cpv_filter)
        fc_stats = compute_doe_field_coverage(data, cpv_filter)

        results["placeholder_stats"].append(ph_stats)
        results["field_coverage"].append(fc_stats)

        logger.info(
            "%s: CPV45=%d, PH-Rate=%.1f%% (valide), NULL-Rate=%.1f%%",
            month,
            ph_stats.cpv45_notices,
            ph_stats.placeholder_rate_valid * 100,
            ph_stats.null_rate * 100,
        )

    return results
