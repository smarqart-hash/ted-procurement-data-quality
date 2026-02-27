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
import math
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import requests
from scipy.stats import chi2_contingency, norm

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


# --- CPV-Branchenvergleich ---

# Labels fuer gaengige CPV-Divisionen (2-Steller)
CPV_DIVISION_LABELS = {
    "09": "Erdoel/Gas/Kohle",
    "14": "Bergbauerzeugnisse",
    "15": "Nahrungsmittel",
    "18": "Bekleidung",
    "22": "Druckerzeugnisse",
    "24": "Chemische Erzeugnisse",
    "30": "Bueromaschinen/IT",
    "31": "Elektro",
    "32": "Rundfunk/Telekommunikation",
    "33": "Medizinprodukte",
    "34": "Transport/Fahrzeuge",
    "35": "Sicherheitsausruestung",
    "37": "Musikinstrumente/Sport",
    "38": "Labor/Optik",
    "39": "Moebel",
    "42": "Industriemaschinen",
    "43": "Bergbaumaschinen",
    "44": "Baustoffe",
    "45": "Bauarbeiten",
    "48": "Software",
    "50": "Reparatur/Wartung",
    "51": "Installation",
    "55": "Hotel/Restaurant",
    "60": "Transportdienstleistungen",
    "63": "Hilfs-/Nebentaetigkeiten",
    "64": "Post/Telekommunikations-DL",
    "65": "Versorgung",
    "66": "Finanzdienstleistungen",
    "70": "Immobilien-DL",
    "71": "Architektur/Ingenieur",
    "72": "IT-Dienstleistungen",
    "73": "Forschung/Entwicklung",
    "75": "Verwaltung/Verteidigung",
    "76": "Erdoel/Gas-DL",
    "77": "Land-/Forstwirtschaft",
    "79": "Unternehmens-DL",
    "80": "Bildung",
    "85": "Gesundheit/Soziales",
    "90": "Abwasser/Abfall",
    "92": "Freizeit/Kultur/Sport",
    "98": "Sonstige DL",
}


def _wilson_ci(
    successes: int, total: int, alpha: float = 0.05
) -> tuple[float, float]:
    """Berechnet Wilson-Konfidenzintervall fuer eine Proportion.

    Args:
        successes: Anzahl Erfolge (Platzhalter)
        total: Stichprobengroesse (Records mit Wert)
        alpha: Signifikanzniveau (bereits Bonferroni-korrigiert uebergeben)

    Returns:
        (lower, upper) Konfidenzintervall
    """
    if total == 0:
        return 0.0, 0.0
    z = norm.ppf(1 - alpha / 2)
    p_hat = successes / total
    denom = 1 + z**2 / total
    center = (p_hat + z**2 / (2 * total)) / denom
    margin = (
        z
        * math.sqrt((p_hat * (1 - p_hat) + z**2 / (4 * total)) / total)
        / denom
    )
    return max(0.0, center - margin), min(1.0, center + margin)


@dataclass
class CpvSectorStats:
    """Aggregierte Platzhalter-Statistiken pro CPV-Division."""

    cpv_division: str
    cpv_label: str
    months_analyzed: int
    total_notices: int
    with_value: int
    null_count: int
    placeholders: int
    # Zwei Metriken (Adversarial-Punkt: valide vs. gesamt)
    ph_rate_valid: float  # PH / with_value
    ph_rate_total: float  # PH / total_notices
    # Wilson 95%-CI auf ph_rate_valid (Bonferroni-korrigiert)
    ph_ci_lower: float
    ph_ci_upper: float
    null_rate: float


def compute_cpv_sector_comparison(
    datasets: list[DoeMonthData],
    min_notices: int = 50,
    alpha: float = 0.05,
) -> list[CpvSectorStats]:
    """Berechnet Platzhalter-Statistiken pro CPV-Division ueber mehrere Monate.

    Aggregiert alle Monate, berechnet Wilson-CI mit Bonferroni-Korrektur
    fuer die Anzahl der resultierenden Divisionen.

    Args:
        datasets: Liste von geparsten DÖE-Monatsdaten
        min_notices: Minimum-Notices pro Division (Filter)
        alpha: Signifikanzniveau (wird Bonferroni-korrigiert)

    Returns:
        Liste von CpvSectorStats, sortiert nach ph_rate_valid absteigend
    """
    if not datasets:
        return []

    # Schritt 1: Pro CPV-Division und Monat aggregieren
    # {cpv_div: {"notices": set, "with_value": int, "null": int, "ph": int, "months": set}}
    agg: dict[str, dict] = {}

    for data in datasets:
        # CPV-Division (2-Steller) pro Notice extrahieren
        notice_cpv: dict[str, str] = {}
        for row in data.classifications:
            code = row.get("mainClassificationCode", "")
            if len(code) >= 2:
                notice_cpv[row["noticeIdentifier"]] = code[:2]

        # Divisionen initialisieren
        for nid, cpv_div in notice_cpv.items():
            if cpv_div not in agg:
                agg[cpv_div] = {
                    "notices": set(),
                    "with_value": 0,
                    "null": 0,
                    "ph": 0,
                    "months": set(),
                }
            agg[cpv_div]["notices"].add(nid)
            agg[cpv_div]["months"].add(data.month)

        # noticeResult auswerten
        for row in data.notice_results:
            nid = row["noticeIdentifier"]
            if nid not in notice_cpv:
                continue
            cpv_div = notice_cpv[nid]

            val_str = row.get("noticeValue", "").strip()
            if not val_str:
                agg[cpv_div]["null"] += 1
                continue

            try:
                val = float(val_str)
            except (ValueError, TypeError):
                agg[cpv_div]["null"] += 1
                continue

            agg[cpv_div]["with_value"] += 1
            if val < PLACEHOLDER_THRESHOLD:
                agg[cpv_div]["ph"] += 1

    # Schritt 2: Filtern nach min_notices
    filtered_divs = {
        div: vals for div, vals in agg.items() if len(vals["notices"]) >= min_notices
    }

    if not filtered_divs:
        return []

    # Schritt 3: Bonferroni-Korrektur
    n_divisions = len(filtered_divs)
    alpha_adj = alpha / n_divisions

    # Schritt 4: CpvSectorStats erstellen
    results = []
    for cpv_div, vals in filtered_divs.items():
        total = len(vals["notices"])
        with_val = vals["with_value"]
        null_ct = vals["null"]
        ph = vals["ph"]

        ph_rate_v = ph / with_val if with_val > 0 else 0.0
        ph_rate_t = ph / total if total > 0 else 0.0
        null_r = null_ct / total if total > 0 else 0.0

        ci_lo, ci_hi = _wilson_ci(ph, with_val, alpha=alpha_adj)

        results.append(
            CpvSectorStats(
                cpv_division=cpv_div,
                cpv_label=CPV_DIVISION_LABELS.get(cpv_div, f"CPV {cpv_div}"),
                months_analyzed=len(vals["months"]),
                total_notices=total,
                with_value=with_val,
                null_count=null_ct,
                placeholders=ph,
                ph_rate_valid=ph_rate_v,
                ph_rate_total=ph_rate_t,
                ph_ci_lower=ci_lo,
                ph_ci_upper=ci_hi,
                null_rate=null_r,
            )
        )

    # Sortieren nach ph_rate_valid absteigend
    results.sort(key=lambda s: s.ph_rate_valid, reverse=True)
    return results


def compute_sector_independence(
    sector_stats: list[CpvSectorStats],
) -> dict:
    """Testet ob Platzhalter-Raten zwischen CPV-Divisionen unabhaengig sind.

    Berechnet Chi²-Test und Cramer's V als Effektgroesse.

    Args:
        sector_stats: Liste von CpvSectorStats (mind. 2)

    Returns:
        Dict mit chi2, p_value, df, cramers_v
    """
    import numpy as np

    # Contingency-Table: Zeilen=Branchen, Spalten=[PH, Nicht-PH]
    table = np.array(
        [[s.placeholders, s.with_value - s.placeholders] for s in sector_stats]
    )

    chi2, p_value, df, _ = chi2_contingency(table)

    # Cramer's V = sqrt(chi2 / (N * min(r-1, c-1)))
    n_total = table.sum()
    min_dim = min(table.shape[0] - 1, table.shape[1] - 1)
    cramers_v = math.sqrt(chi2 / (n_total * min_dim)) if n_total > 0 and min_dim > 0 else 0.0

    return {
        "chi2": float(chi2),
        "p_value": float(p_value),
        "df": int(df),
        "cramers_v": float(cramers_v),
    }
