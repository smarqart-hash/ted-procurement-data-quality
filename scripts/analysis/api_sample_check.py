"""API-Stichprobe: Export-Artefakt vs Eingabefehler bei TED-Platzhaltern.

Prueft ob VALUE_EURO=0.01 aus dem CSV-Export ein Artefakt ist
(TED ersetzt NULL durch 0.01) oder ein echter Eingabefehler
(Vergabestelle hat 0.01 eingetragen).
"""

import logging
import re

import pandas as pd

from scripts.enrichment.ted_fulltext import fetch_notice_detail

logger = logging.getLogger(__name__)


def select_sample_records(
    df: pd.DataFrame,
    n: int = 20,
    seed: int = 42,
) -> pd.DataFrame:
    """Zieht stratifizierte Stichprobe aus Platzhalter-Records.

    Stratifiziert nach YEAR fuer zeitliche Diversitaet.

    Args:
        df: DataFrame mit Platzhalter-Records (VALUE_EURO < 100)
        n: Anzahl gewuenschter Stichproben
        seed: Zufallsseed

    Returns:
        Stichproben-DataFrame
    """
    if len(df) <= n:
        return df.copy().reset_index(drop=True)

    # Stratifizierte Stichprobe nach Jahr
    if "YEAR" in df.columns:
        years = df["YEAR"].nunique()
        per_year = max(1, n // years)
        sampled = (
            df.groupby("YEAR", group_keys=False)
            .apply(lambda g: g.sample(n=min(len(g), per_year), random_state=seed))
        )
        # Auffuellen falls zu wenig
        if len(sampled) < n:
            remaining = df.drop(sampled.index)
            extra = remaining.sample(
                n=min(n - len(sampled), len(remaining)),
                random_state=seed,
            )
            sampled = pd.concat([sampled, extra])
        # Kuerzen falls zu viel
        if len(sampled) > n:
            sampled = sampled.sample(n=n, random_state=seed)
    else:
        sampled = df.sample(n=n, random_state=seed)

    return sampled.reset_index(drop=True)


def extract_notice_id_from_url(url: str) -> str | None:
    """Extrahiert Notice-ID aus TED-URL.

    URL-Muster: ted.europa.eu/udl?uri=TED:NOTICE:81-2019:TEXT:EN:HTML
    API-Format: 81-2019
    """
    match = re.search(r"NOTICE:(\d+-\d{4})", str(url))
    return match.group(1) if match else None


def parse_notice_value(notice: dict | None) -> float | None:
    """Extrahiert Auftragswert aus TED-API-Response.

    Sucht in lots[].awardedValue.amount und totalValue.amount.

    Args:
        notice: JSON-dict von TED API

    Returns:
        Wert in EUR oder None wenn nicht vorhanden
    """
    if notice is None:
        return None

    # Versuch 1: lots[0].awardedValue
    lots = notice.get("lots", [])
    if lots:
        for lot in lots:
            awarded = lot.get("awardedValue")
            if awarded and isinstance(awarded, dict):
                amount = awarded.get("amount")
                if amount is not None:
                    return float(amount)

    # Versuch 2: totalValue
    total = notice.get("totalValue")
    if total and isinstance(total, dict):
        amount = total.get("amount")
        if amount is not None:
            return float(amount)

    return None


def classify_artefact(
    csv_value: float,
    api_value: float | None | str,
) -> str:
    """Klassifiziert einen Platzhalter-Record.

    Args:
        csv_value: Wert aus CSV (z.B. 0.01)
        api_value: Wert aus API (None, float, oder "API_ERROR")

    Returns:
        "export_artefact" | "input_error" | "discrepancy" | "api_error"
    """
    if api_value == "API_ERROR" or isinstance(api_value, str):
        return "api_error"

    if api_value is None:
        return "export_artefact"

    if abs(api_value - csv_value) < 0.001:
        return "input_error"

    return "discrepancy"


def summarize_api_check(records: list[dict]) -> dict:
    """Zusammenfassung der API-Stichprobe.

    Args:
        records: Liste von dicts mit mindestens "classification"

    Returns:
        dict mit Zaehlung pro Typ + Gesamt-Conclusion
    """
    from collections import Counter

    counts = Counter(r["classification"] for r in records)

    n_export = counts.get("export_artefact", 0)
    n_input = counts.get("input_error", 0)
    n_disc = counts.get("discrepancy", 0)
    n_err = counts.get("api_error", 0)
    n_total = len(records)
    n_valid = n_export + n_input + n_disc

    # Conclusion basierend auf Mehrheit der validen Checks
    if n_valid == 0:
        conclusion = "inconclusive"
    elif n_export > n_valid / 2:
        conclusion = "likely_export_artefact"
    elif n_input > n_valid / 2:
        conclusion = "likely_input_error"
    else:
        conclusion = "mixed"

    return {
        "n_total": n_total,
        "n_export_artefact": n_export,
        "n_input_error": n_input,
        "n_discrepancy": n_disc,
        "n_api_error": n_err,
        "conclusion": conclusion,
    }
