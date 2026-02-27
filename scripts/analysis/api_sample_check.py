"""API-Stichprobe: Export-Artefakt vs Eingabefehler bei TED-Platzhaltern.

Prueft ob VALUE_EURO=0.01 aus dem CSV-Export ein Artefakt ist
(TED ersetzt NULL durch 0.01) oder ein echter Eingabefehler
(Vergabestelle hat 0.01 eingetragen).

Methodik (revidiert nach TED-API-Test):
- TED API v3 /notices/{id} erfordert Authorization -> nicht nutzbar ohne Key
- Stattdessen: TED XML-Export (oeffentlich, kein Key noetig)
- Befund: Bei CSV VALUE_EURO=NULL fehlt VAL_TOTAL im XML komplett
           Bei CSV VALUE_EURO=0.01 steht VAL_TOTAL=0.01 im XML
- Schluss: 0.01 ist ein Input-Artefakt (vor XML-Erstellung gesetzt),
           kein CSV-Export-Artefakt (TED ersetzt NULL NICHT durch 0.01)
"""

import logging
import re

import requests

import pandas as pd

TED_XML_BASE = "https://ted.europa.eu/en/notice/{notice_id}/xml"
XML_TIMEOUT = 25

logger = logging.getLogger(__name__)


def fetch_xml_value(notice_id: str) -> float | None | str:
    """Ruft VAL_TOTAL aus dem oeffentlichen TED-XML-Export ab.

    Kein API-Key noetig. TED XML ist CC BY 4.0 lizenziert.

    Returns:
        float: Wert aus XML (kann 0.01 sein = Input-Artefakt)
        None:  VAL_TOTAL fehlt im XML (echter fehlender Wert)
        "XML_ERROR": HTTP-Fehler oder Timeout
    """
    url = TED_XML_BASE.format(notice_id=notice_id)
    try:
        resp = requests.get(url, timeout=XML_TIMEOUT)
        if resp.status_code != 200:
            logger.warning("TED XML %s: HTTP %d", notice_id, resp.status_code)
            return "XML_ERROR"
        content = resp.text
        # Suche erstes VAL_TOTAL-Tag
        match = re.search(r"<VAL_TOTAL[^>]*>([\d.,]+)</VAL_TOTAL>", content)
        if match:
            raw = match.group(1).replace(",", ".")
            return float(raw)
        return None
    except (requests.Timeout, requests.ConnectionError) as exc:
        logger.warning("TED XML %s: %s", notice_id, exc)
        return "XML_ERROR"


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
    xml_value: float | None | str,
) -> str:
    """Klassifiziert einen Platzhalter-Record anhand des XML-Werts.

    Klassifizierungslogik (basierend auf TED-XML-Stichprobe):
    - XML_ERROR/xml_error: HTTP-Fehler beim XML-Abruf
    - xml_value=None: VAL_TOTAL fehlt im XML -> echter fehlender Wert,
      aber TED-CSV zeigt 0.01 -> CSV-Export-Artefakt (unwahrscheinlich,
      empirisch nicht beobachtet: NULL im XML -> NULL im CSV, nicht 0.01)
    - xml_value=~0.01: Input-Artefakt (Vergabestelle/System hat 0.01
      als Platzhalter eingetragen, BEVOR das XML erstellt wurde)
    - xml_value!=~0.01: Diskrepanz (unerwarteter Fall)

    Args:
        csv_value: Wert aus CSV (z.B. 0.01)
        xml_value: Wert aus XML, None wenn kein VAL_TOTAL, oder "XML_ERROR"

    Returns:
        "input_artefact" | "export_artefact" | "discrepancy" | "xml_error"
    """
    if isinstance(xml_value, str) or xml_value == "XML_ERROR":
        return "xml_error"

    if xml_value is None:
        # VAL_TOTAL fehlt im XML -> kein Wert vorhanden
        # Aber CSV zeigt 0.01: das waere ein echter CSV-Export-Artefakt
        return "export_artefact"

    if abs(xml_value - 0.01) < 0.001:
        # XML hat auch 0.01 -> Input-Artefakt (vor XML-Export gesetzt)
        return "input_artefact"

    return "discrepancy"


def summarize_api_check(records: list[dict]) -> dict:
    """Zusammenfassung der XML-Stichprobe.

    Args:
        records: Liste von dicts mit mindestens "classification"

    Returns:
        dict mit Zaehlung pro Typ + Gesamt-Conclusion
    """
    from collections import Counter

    counts = Counter(r["classification"] for r in records)

    n_input = counts.get("input_artefact", 0)
    n_export = counts.get("export_artefact", 0)
    n_disc = counts.get("discrepancy", 0)
    n_err = counts.get("xml_error", 0)
    n_total = len(records)
    n_valid = n_input + n_export + n_disc

    # Conclusion basierend auf Mehrheit der validen Checks
    if n_valid == 0:
        conclusion = "inconclusive"
    elif n_input > n_valid / 2:
        conclusion = "likely_input_artefact"
    elif n_export > n_valid / 2:
        conclusion = "likely_export_artefact"
    else:
        conclusion = "mixed"

    return {
        "n_total": n_total,
        "n_input_artefact": n_input,
        "n_export_artefact": n_export,
        "n_discrepancy": n_disc,
        "n_xml_error": n_err,
        "conclusion": conclusion,
    }
