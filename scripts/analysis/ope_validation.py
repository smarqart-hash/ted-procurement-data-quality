"""OPE-Anomalie-Validierung: 20 Stichproben-Notices via TED XML pruefen.

Nutzt den oeffentlichen TED XML-Export (kein API-Key noetig).
TED API v3 erfordert Authorization → XML-Endpoint als Fallback.
"""

import json
import logging
import re
import time
from pathlib import Path

import pandas as pd
import requests

from scripts.analysis.cluster_investigation import IND_COLS, find_ope_anomalies
from scripts.analysis.deepdive import validate_ope_top_n
from scripts.analysis.lead_investigation import sample_ope_for_review

logger = logging.getLogger(__name__)

TED_XML_BASE = "https://ted.europa.eu/en/notice/{notice_id}/xml"
TED_WEB_URL = "https://ted.europa.eu/en/notice/-/detail/{notice_id}"
XML_TIMEOUT = 30
REQUEST_DELAY = 0.2  # Fair Use

# Rahmenvertrags-Signalwoerter
_FRAMEWORK_RE = re.compile(
    r"rahmenvereinbarung|rahmenvertrag|framework\s*agreement",
    re.IGNORECASE,
)

# Erklaerbare Muster im Vergabetext
_EXPLANATION_PATTERNS = {
    "rahmenvertrag": re.compile(
        r"rahmenvereinbarung|rahmenvertrag|framework\s*agreement", re.IGNORECASE
    ),
    "spezialisierung": re.compile(
        r"spezial|einzigartig|alleinst|monopol|patentiert|exklusiv|unique|sole\s*source",
        re.IGNORECASE,
    ),
    "notfall": re.compile(
        r"dringend|notfall|eilbedürftig|sofort|unverzüglich|urgent|emergency",
        re.IGNORECASE,
    ),
    "sicherheit": re.compile(
        r"sicherheit|geheim|vertraulich|security|classified|confidential",
        re.IGNORECASE,
    ),
    "nachtraeg": re.compile(
        r"nachtrag|zusatzauftrag|aenderung|ergänzung|modification|amendment|supplementary",
        re.IGNORECASE,
    ),
}


def _extract_text_from_xml(xml_content: str) -> str:
    """Extrahiert lesbaren Text aus TED-XML (Titel, Beschreibung, Lose)."""
    parts = []

    # TITLE-Felder
    for title_block in re.findall(r"<TITLE[^>]*>(.*?)</TITLE>", xml_content, re.DOTALL):
        paragraphs = re.findall(r"<P>(.*?)</P>", title_block, re.DOTALL)
        parts.extend(paragraphs)

    # TITLE_CONTRACT-Felder
    for title_block in re.findall(
        r"<TITLE_CONTRACT[^>]*>(.*?)</TITLE_CONTRACT>", xml_content, re.DOTALL
    ):
        paragraphs = re.findall(r"<P>(.*?)</P>", title_block, re.DOTALL)
        parts.extend(paragraphs)

    # SHORT_DESCR-Felder
    for desc_block in re.findall(
        r"<SHORT_DESCR[^>]*>(.*?)</SHORT_DESCR>", xml_content, re.DOTALL
    ):
        paragraphs = re.findall(r"<P>(.*?)</P>", desc_block, re.DOTALL)
        parts.extend(paragraphs)

    # INFO_ADD (Zusaetzliche Angaben)
    for info_block in re.findall(
        r"<INFO_ADD[^>]*>(.*?)</INFO_ADD>", xml_content, re.DOTALL
    ):
        paragraphs = re.findall(r"<P>(.*?)</P>", info_block, re.DOTALL)
        parts.extend(paragraphs)

    # HTML/XML-Tags entfernen
    clean = " ".join(parts)
    clean = re.sub(r"<[^>]+>", " ", clean)
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean


def _check_framework_xml(xml_content: str) -> bool:
    """Prueft ob XML eine Rahmenvereinbarung enthaelt."""
    # Explizites FRAMEWORK-Tag
    if re.search(r"<FRAMEWORK", xml_content):
        return True
    # Textsuche als Fallback
    text = _extract_text_from_xml(xml_content)
    return bool(_FRAMEWORK_RE.search(text))


def _extract_nb_tenders(xml_content: str) -> int | None:
    """Extrahiert Anzahl Angebote aus XML."""
    match = re.search(
        r"<NB_TENDERS_RECEIVED[^>]*>(\d+)</NB_TENDERS_RECEIVED>", xml_content
    )
    if match:
        return int(match.group(1))
    return None


def _classify_notice(
    text: str,
    framework: bool,
    indicators: dict,
    n_offers_xml: int | None,
) -> tuple[str, str]:
    """Klassifiziert eine Notice basierend auf Text und Indikatoren.

    Returns:
        (classification, explanation) — classification ist
        'erklaerbar' / 'unklar' / 'auffaellig'
    """
    reasons = []

    # Rahmenvertrag erklaert oft hohe Repeat-Winner-Werte
    if framework:
        reasons.append("Rahmenvereinbarung erklaert wiederholte Vergabe")

    # Textbasierte Erklaerungen suchen
    for label, pattern in _EXPLANATION_PATTERNS.items():
        if label == "rahmenvertrag":
            continue  # Schon oben geprueft
        if pattern.search(text):
            reasons.append(f"Texthinweis: {label}")

    # Indikator-spezifische Logik
    ind_1 = indicators.get("ind_1_single_bidder")
    ind_3 = indicators.get("ind_3_procedure_transparency")
    ind_4 = indicators.get("ind_4_repeat_winner")
    ind_5 = indicators.get("ind_5_price_anomaly")
    ind_6 = indicators.get("ind_6_contract_splitting")

    # Single Bidder bei OPE ist per se auffaellig
    if ind_1 is not None and ind_1 > 0.5:
        # Aber: Spezialisierung oder wenige Anbieter kann erklaeren
        if not any("spezialisierung" in r for r in reasons):
            reasons.append("Einzelbieter in offenem Verfahren ohne erkennbaren Grund")

    # Hoher Repeat-Winner bei Rahmenvertrag ist normal
    if ind_4 is not None and ind_4 > 0.5 and framework:
        reasons.append("Repeat-Winner durch Rahmenvertrag erklaerbar")

    # Preisanomalie mit plausiblem Wert
    if ind_5 is not None and ind_5 > 0.5 and not any("preis" in r.lower() for r in reasons):
        reasons.append("Preisanomalie ohne erkennbare Erklaerung")

    # Klassifikation
    has_explanation = any(
        keyword in r
        for r in reasons
        for keyword in ["erklaer", "Rahmen", "Texthinweis"]
    )
    has_concern = any(
        keyword in r
        for r in reasons
        for keyword in ["ohne erkennbar", "Einzelbieter in offenem"]
    )

    if has_explanation and not has_concern:
        classification = "erklaerbar"
    elif has_concern and not has_explanation:
        classification = "auffaellig"
    elif has_concern and has_explanation:
        classification = "unklar"
    else:
        # Kein klarer Hinweis in Text oder Indikatoren
        classification = "unklar"

    explanation = "; ".join(reasons) if reasons else "Keine klare Erklaerung im Vergabetext"
    return classification, explanation


def fetch_and_validate_notice(
    notice_id: str | int,
    indicators: dict,
    meta_row: dict,
) -> dict:
    """Ruft eine Notice via TED XML ab und validiert sie.

    Args:
        notice_id: ID_NOTICE_CAN (numerisch, wird in TED-Format konvertiert)
        indicators: dict mit ind_1 bis ind_8, integrity_index
        meta_row: dict mit CAE_NAME, WIN_NAME, VALUE_EURO etc.

    Returns:
        Validierungsergebnis als dict
    """
    # Notice-ID konvertieren: 201981 -> 81-2019
    nid_str = str(int(notice_id))
    # Format: YYYYNNNNN -> NNNNN-YYYY (Jahr = erste 4 Ziffern)
    year = nid_str[:4]
    seq = nid_str[4:]
    ted_nid = f"{seq}-{year}"

    ted_url = TED_WEB_URL.format(notice_id=ted_nid)
    xml_url = TED_XML_BASE.format(notice_id=ted_nid)

    result = {
        "notice_id": int(notice_id),
        "ted_notice_id": ted_nid,
        "ted_url": ted_url,
        "buyer": meta_row.get("CAE_NAME", ""),
        "supplier": meta_row.get("WIN_NAME", ""),
        "value_euro": meta_row.get("VALUE_EURO"),
        "n_offers": meta_row.get("NUMBER_OFFERS"),
        "cpv": meta_row.get("CPV", ""),
        "integrity_index": indicators.get("integrity_index"),
        "indicators": {
            col: indicators.get(col) for col in IND_COLS if col in indicators
        },
    }

    try:
        resp = requests.get(xml_url, timeout=XML_TIMEOUT)
        if resp.status_code != 200:
            logger.warning("TED XML %s: HTTP %d", ted_nid, resp.status_code)
            result.update(
                {
                    "framework_detected": None,
                    "text_excerpt": "",
                    "classification": "api_unavailable",
                    "explanation": f"HTTP {resp.status_code}",
                    "n_offers_xml": None,
                }
            )
            return result

        xml_content = resp.text
        text = _extract_text_from_xml(xml_content)
        framework = _check_framework_xml(xml_content)
        n_offers_xml = _extract_nb_tenders(xml_content)

        classification, explanation = _classify_notice(
            text, framework, indicators, n_offers_xml
        )

        result.update(
            {
                "framework_detected": framework,
                "text_excerpt": text[:200],
                "classification": classification,
                "explanation": explanation,
                "n_offers_xml": n_offers_xml,
            }
        )

    except (requests.Timeout, requests.ConnectionError) as exc:
        logger.warning("TED XML %s: %s", ted_nid, exc)
        result.update(
            {
                "framework_detected": None,
                "text_excerpt": "",
                "classification": "api_unavailable",
                "explanation": str(exc),
                "n_offers_xml": None,
            }
        )

    return result


def validate_ope_sample(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    n: int = 20,
    seed: int = 42,
    delay: float = REQUEST_DELAY,
) -> list[dict]:
    """Kompletter Validierungs-Workflow: Stichprobe ziehen und via TED XML pruefen.

    Args:
        scores: integrity_scores.parquet
        meta: ted_cpv45_de_2018_2023_clean.parquet
        n: Stichprobengroesse
        seed: Random-Seed
        delay: Pause zwischen API-Calls (Fair Use)

    Returns:
        Liste von Validierungsergebnissen
    """
    # Schritt 1: OPE-Anomalien finden und filtern
    ope = find_ope_anomalies(scores, meta)
    logger.info("OPE-Anomalien gefunden: %d", len(ope))

    ope_validated = validate_ope_top_n(ope, meta, top_n=200, min_value_eur=100)
    logger.info("Validierte OPE (Top 200): %d", len(ope_validated))

    sample = sample_ope_for_review(ope_validated, n=n, seed=seed)
    logger.info("Stichprobe gezogen: %d Notices", len(sample))

    # Schritt 2: Jede Notice via TED XML abrufen und validieren
    results = []
    for i, (_, row) in enumerate(sample.iterrows()):
        nid = row["ID_NOTICE_CAN"]

        # Indikator-Werte aus scores holen
        score_row = scores[scores["ID_NOTICE_CAN"] == nid]
        if score_row.empty:
            logger.warning("Keine Scores fuer %s", nid)
            continue
        indicators = score_row.iloc[0].to_dict()

        # Meta-Daten holen
        meta_row = meta[meta["ID_NOTICE_CAN"] == nid]
        if meta_row.empty:
            logger.warning("Keine Meta-Daten fuer %s", nid)
            continue
        meta_dict = meta_row.iloc[0].to_dict()

        result = fetch_and_validate_notice(nid, indicators, meta_dict)
        results.append(result)

        logger.info(
            "[%d/%d] %s → %s (%s)",
            i + 1,
            len(sample),
            result["ted_notice_id"],
            result["classification"],
            result["explanation"][:60],
        )

        # Fair Use Delay
        if i < len(sample) - 1:
            time.sleep(delay)

    return results


def save_results(results: list[dict], output_path: str | Path) -> None:
    """Speichert Validierungsergebnisse als JSON."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # NaN/None-sichere Serialisierung
    def _clean(obj):
        if isinstance(obj, float) and (pd.isna(obj) or obj != obj):
            return None
        if isinstance(obj, (pd.Timestamp,)):
            return str(obj)
        if hasattr(obj, "item"):  # numpy scalar
            return obj.item()
        return obj

    clean_results = []
    for r in results:
        clean = {}
        for k, v in r.items():
            if isinstance(v, dict):
                clean[k] = {kk: _clean(vv) for kk, vv in v.items()}
            else:
                clean[k] = _clean(v)
        clean_results.append(clean)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(clean_results, f, ensure_ascii=False, indent=2)

    logger.info("Ergebnisse gespeichert: %s (%d Notices)", output_path, len(results))


def print_summary(results: list[dict]) -> None:
    """Gibt Zusammenfassung auf stdout aus."""
    counts = {}
    for r in results:
        cls = r.get("classification", "unbekannt")
        counts[cls] = counts.get(cls, 0) + 1

    total = len(results)
    print(f"\n{'='*60}")
    print(f"OPE-Anomalie-Validierung: {total} Notices geprueft")
    print(f"{'='*60}")
    for cls in ["erklaerbar", "unklar", "auffaellig", "api_unavailable"]:
        n = counts.get(cls, 0)
        pct = n / total * 100 if total > 0 else 0
        print(f"  {cls:<20s}: {n:>3d} ({pct:5.1f}%)")
    print(f"{'='*60}")

    # Detail-Tabelle
    print(f"\n{'Notice-ID':<12s} {'Klassifikation':<16s} {'Score':>6s} {'Wert EUR':>12s} {'Erklaerung'}")
    print("-" * 90)
    for r in results:
        nid = r.get("ted_notice_id", "?")
        cls = r.get("classification", "?")
        score = r.get("integrity_index")
        value = r.get("value_euro")
        expl = r.get("explanation", "")[:50]
        score_str = f"{score:.3f}" if score is not None else "N/A"
        value_str = f"{value:,.0f}" if value is not None else "N/A"
        print(f"  {nid:<12s} {cls:<16s} {score_str:>6s} {value_str:>12s} {expl}")

    # Rahmenvertrags-Anteil
    fw_count = sum(1 for r in results if r.get("framework_detected") is True)
    print(f"\nRahmenvertraege erkannt: {fw_count}/{total}")


def main():
    """Hauptfunktion: Laden, Validieren, Speichern."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    scores = pd.read_parquet("data/processed/integrity_scores.parquet")
    meta = pd.read_parquet("data/processed/ted_cpv45_de_2018_2023_clean.parquet")

    results = validate_ope_sample(scores, meta, n=20, seed=42, delay=0.2)

    output_path = "data/processed/ope_validation_results.json"
    save_results(results, output_path)
    print_summary(results)


if __name__ == "__main__":
    main()
