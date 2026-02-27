"""Validierung der Top-20 Buyer-Supplier-Paare via TED API.

Laedt die 157 zirkularitaetsbereinigten Paare, waehlt die Top-20 nach mean_score,
ruft pro Paar bis zu 5 Notices via TED Search API ab und klassifiziert jedes Paar.

Notice-ID-Konvertierung: ID_NOTICE_CAN (z.B. 2019531825) -> ND-Format (531825-2019)
Die ersten 4 Zeichen = Jahr, der Rest = Notice-Nummer.
"""
import json
import logging
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

# Projekt-Root
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.analysis.statistical_hardening import find_pairs_without_circularity

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

# --- Konfiguration ---
MAX_PAIRS = 20
MAX_NOTICES_PER_PAIR = 5
API_DELAY = 0.2  # Sekunden zwischen API-Calls
TED_SEARCH_URL = "https://api.ted.europa.eu/v3/notices/search"
REQUEST_TIMEOUT = 30
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "pairs_validation_results.json"

# Rahmenvertrags-Signalwoerter
FRAMEWORK_KEYWORDS = [
    "rahmenvereinbarung", "rahmenvertrag", "framework agreement",
    "framework contract", "accord-cadre",
]


def id_notice_to_nd(id_notice_can: str) -> str:
    """Konvertiert ID_NOTICE_CAN (z.B. '2019531825') in ND-Format ('531825-2019').

    Die ersten 4 Zeichen sind das Jahr, der Rest ist die Notice-Nummer.
    """
    s = str(int(float(id_notice_can)))
    year = s[:4]
    number = s[4:]
    return f"{number}-{year}"


def fetch_notice_via_search(nd: str) -> dict | None:
    """Ruft eine Notice via TED Search API ab.

    Args:
        nd: Notice-ID im ND-Format (z.B. '531825-2019')

    Returns:
        dict mit Notice-Daten oder None bei Fehler
    """
    payload = {
        "query": f'ND = "{nd}"',
        "limit": 1,
        "fields": ["ND", "TI", "TD", "NC", "PR", "OL"],
    }
    try:
        resp = requests.post(TED_SEARCH_URL, json=payload, timeout=REQUEST_TIMEOUT)
        if resp.status_code == 200:
            data = resp.json()
            notices = data.get("notices", [])
            if notices:
                return notices[0]
            logger.warning("TED Search: Keine Treffer fuer ND=%s", nd)
            return None
        logger.warning("TED Search ND=%s: HTTP %d", nd, resp.status_code)
        return None
    except (requests.Timeout, requests.ConnectionError) as exc:
        logger.warning("TED Search ND=%s: %s", nd, exc)
        return None


def fetch_notice_xml(nd: str) -> str | None:
    """Laedt den XML-Volltext einer Notice fuer Text-Extraktion.

    Args:
        nd: Notice-ID im ND-Format

    Returns:
        XML-String oder None
    """
    url = f"https://ted.europa.eu/en/notice/{nd}/xml"
    try:
        resp = requests.get(url, timeout=REQUEST_TIMEOUT)
        if resp.status_code == 200:
            return resp.text
        return None
    except (requests.Timeout, requests.ConnectionError):
        return None


def extract_text_from_search_result(notice: dict) -> str:
    """Extrahiert lesbaren Text aus einem Search-Ergebnis.

    Args:
        notice: dict aus der TED Search API

    Returns:
        Zusammengefuegter Text (Titel + Beschreibung)
    """
    parts = []

    # Titel (multilingual dict)
    ti = notice.get("TI", {})
    if isinstance(ti, dict):
        # Deutsch bevorzugen, sonst Englisch, sonst erstes
        text = ti.get("deu") or ti.get("eng") or next(iter(ti.values()), "")
        if text:
            parts.append(text)
    elif isinstance(ti, str):
        parts.append(ti)

    return " ".join(parts)


def check_framework_in_text(text: str) -> bool:
    """Prueft ob ein Text Rahmenvertrags-Signalwoerter enthaelt."""
    text_lower = text.lower()
    return any(kw in text_lower for kw in FRAMEWORK_KEYWORDS)


def check_framework_in_notice(notice: dict) -> bool:
    """Prueft ob eine Notice eine Rahmenvereinbarung ist.

    Prueft sowohl Textfelder als auch strukturierte Felder.
    """
    # Text-basierte Pruefung
    text = extract_text_from_search_result(notice)
    if check_framework_in_text(text):
        return True

    # TD-Feld (Type of Document) kann Framework-Hinweise enthalten
    td = notice.get("TD", "")
    if isinstance(td, str) and "framework" in td.lower():
        return True

    # PR-Feld (Procedure) kann auch Hinweise enthalten
    pr = notice.get("PR", "")
    if isinstance(pr, str) and "framework" in pr.lower():
        return True

    return False


def load_pairs():
    """Laedt die zirkularitaetsbereinigten Paare."""
    scores = pd.read_parquet(PROJECT_ROOT / "data" / "processed" / "integrity_scores.parquet")
    meta = pd.read_parquet(PROJECT_ROOT / "data" / "processed" / "ted_cpv45_de_2018_2023_clean.parquet")

    pairs_clean, n_dropped = find_pairs_without_circularity(
        scores, meta, min_count=3, min_score=0.35
    )
    logger.info(
        "Bereinigte Paare: %d (davon %d durch Zirkularitaet entfernt)",
        len(pairs_clean), n_dropped,
    )
    return pairs_clean, scores, meta


def get_pair_notices(buyer: str, supplier: str, meta: pd.DataFrame) -> list[str]:
    """Findet Notice-IDs fuer ein Buyer-Supplier-Paar (als ND-Format)."""
    mask = (meta["CAE_NAME"] == buyer) & (meta["WIN_NAME"] == supplier)
    raw_ids = meta.loc[mask, "ID_NOTICE_CAN"].dropna().unique().tolist()
    return [id_notice_to_nd(str(int(n))) for n in raw_ids]


def get_pair_metadata(
    buyer: str, supplier: str, meta: pd.DataFrame, scores: pd.DataFrame
) -> dict:
    """Sammelt Metadaten fuer ein Paar aus lokalen Daten."""
    mask = (meta["CAE_NAME"] == buyer) & (meta["WIN_NAME"] == supplier)
    pair_meta = meta.loc[mask].copy()

    # Werte berechnen
    values = pair_meta["VALUE_EURO"].dropna()
    # Platzhalter rausfiltern
    values_clean = values[values >= 100]

    offers = pair_meta["NUMBER_OFFERS"].dropna()
    years = sorted([int(y) for y in pair_meta["YEAR"].dropna().unique()])

    # CPV-Diversitaet
    cpvs = pair_meta["CPV"].dropna().unique()
    cpv_codes = [str(c)[:5] for c in cpvs]
    cpv_unique = list(set(cpv_codes))

    return {
        "mean_value": float(values_clean.mean()) if len(values_clean) > 0 else None,
        "std_value": float(values_clean.std()) if len(values_clean) > 1 else None,
        "mean_offers": float(offers.mean()) if len(offers) > 0 else None,
        "min_offers": float(offers.min()) if len(offers) > 0 else None,
        "years_active": years,
        "n_years": len(years),
        "cpv_codes": cpv_unique,
        "cpv_diversity": len(cpv_unique),
    }


def classify_pair(
    framework_rate: float,
    cpv_diversity: int,
    mean_offers: float | None,
    min_offers: float | None,
    n_contracts: int,
    n_api_checked: int,
) -> tuple[str, str]:
    """Klassifiziert ein Paar basierend auf gesammelten Daten.

    Returns:
        (classification, explanation)
    """
    # Rahmenvertrag dominant
    if framework_rate >= 0.5:
        return (
            "rahmenvertrag",
            f"Rahmenvertragsrate {framework_rate:.0%} -- wiederholte Vergaben an gleichen "
            f"Auftragnehmer sind bei Rahmenvereinbarungen regulaer.",
        )

    # Spezialisierung: Nur 1 CPV-Bereich
    if cpv_diversity == 1 and mean_offers is not None and mean_offers >= 1.5:
        return (
            "spezialisierung",
            f"Nur 1 CPV-Division mit durchschnittlich {mean_offers:.1f} Angeboten -- "
            f"spezialisierter Nischenanbieter plausibel.",
        )

    # Monopol: Alle Single-Bidder
    if mean_offers is not None and mean_offers <= 1.0:
        return (
            "monopol",
            f"Alle Vergaben sind Single-Bidder (mean_offers={mean_offers:.1f}) -- "
            f"kein Wettbewerb sichtbar.",
        )

    # Auffaellig: Wenig Wettbewerb + viele Vergaben
    if min_offers is not None and min_offers <= 1.0 and n_contracts >= 5:
        return (
            "auffaellig",
            f"{n_contracts} Vergaben, mindestens eine ohne Wettbewerb "
            f"(min_offers={min_offers:.0f}), kein Rahmenvertrag erkannt.",
        )

    # Unklar
    return (
        "unklar",
        f"Keine eindeutige Erklaerung. {n_contracts} Vergaben, "
        f"CPV-Diversitaet={cpv_diversity}, mean_offers={mean_offers}.",
    )


def validate_pair(
    buyer: str,
    supplier: str,
    mean_score: float,
    meta: pd.DataFrame,
    scores: pd.DataFrame,
    pair_idx: int,
) -> dict:
    """Validiert ein einzelnes Paar via TED API und lokalen Daten."""
    logger.info(
        "[%d/20] %s <-> %s",
        pair_idx + 1, buyer[:40], supplier[:40],
    )

    # Notice-IDs im ND-Format finden
    notice_nds = get_pair_notices(buyer, supplier, meta)
    n_contracts = len(notice_nds)

    # Max 5 Notices abrufen
    sample_nds = notice_nds[:MAX_NOTICES_PER_PAIR]

    # Lokale Metadaten sammeln
    pair_info = get_pair_metadata(buyer, supplier, meta, scores)

    # TED Search API abrufen
    api_results = {}
    for i, nd in enumerate(sample_nds):
        notice = fetch_notice_via_search(nd)
        if notice is not None:
            api_results[nd] = notice
        if i < len(sample_nds) - 1:
            time.sleep(API_DELAY)
    n_api_checked = len(api_results)

    logger.info(
        "  API: %d/%d erfolgreich abgerufen",
        n_api_checked, len(sample_nds),
    )

    # Framework-Check und Text-Extraktion
    framework_count = 0
    text_excerpts = []
    for nd, notice_data in api_results.items():
        is_fw = check_framework_in_notice(notice_data)
        if is_fw:
            framework_count += 1
        text = extract_text_from_search_result(notice_data)
        text_excerpts.append({
            "notice_id": nd,
            "is_framework": is_fw,
            "text_excerpt": text[:200] if text else "",
        })

    framework_rate = framework_count / n_api_checked if n_api_checked > 0 else 0.0

    # Klassifikation
    classification, explanation = classify_pair(
        framework_rate=framework_rate,
        cpv_diversity=pair_info["cpv_diversity"],
        mean_offers=pair_info["mean_offers"],
        min_offers=pair_info["min_offers"],
        n_contracts=n_contracts,
        n_api_checked=n_api_checked,
    )

    logger.info(
        "  -> %s (fw_rate=%.0f%%, offers=%.1f, api=%d/%d)",
        classification, framework_rate * 100,
        pair_info["mean_offers"] or 0, n_api_checked, len(sample_nds),
    )

    return {
        "buyer": buyer,
        "supplier": supplier,
        "n_contracts": n_contracts,
        "mean_score": round(float(mean_score), 4),
        "mean_value": round(pair_info["mean_value"], 2) if pair_info["mean_value"] else None,
        "std_value": round(pair_info["std_value"], 2) if pair_info["std_value"] else None,
        "mean_offers": round(pair_info["mean_offers"], 2) if pair_info["mean_offers"] else None,
        "years_active": pair_info["years_active"],
        "n_years": pair_info["n_years"],
        "cpv_codes": pair_info["cpv_codes"],
        "cpv_diversity": pair_info["cpv_diversity"],
        "framework_rate": round(framework_rate, 3),
        "n_api_checked": n_api_checked,
        "n_api_requested": len(sample_nds),
        "classification": classification,
        "explanation": explanation,
        "sample_notice_ids": sample_nds,
        "text_excerpts": text_excerpts,
    }


def main():
    """Hauptfunktion: Laedt Paare, validiert Top-20, speichert Ergebnis."""
    logger.info("=== Buyer-Supplier-Paare TED-Validierung ===")

    # Schritt 1: Paare laden
    pairs_clean, scores, meta = load_pairs()
    logger.info("Top-20 Paare nach mean_score_clean auswaehlen...")

    # Schritt 2: Top-20 auswaehlen
    top_20 = pairs_clean.nlargest(MAX_PAIRS, "mean_score_clean")
    logger.info(
        "Top-20 Score-Range: %.4f -- %.4f",
        top_20["mean_score_clean"].min(), top_20["mean_score_clean"].max(),
    )

    # Schritt 3+4: Jedes Paar validieren
    results = []
    for _idx, row in top_20.iterrows():
        result = validate_pair(
            buyer=row["CAE_NAME"],
            supplier=row["WIN_NAME"],
            mean_score=row["mean_score_clean"],
            meta=meta,
            scores=scores,
            pair_idx=len(results),
        )
        results.append(result)

    # Schritt 5: Ergebnisse speichern
    output = {
        "metadata": {
            "n_pairs_total_clean": len(pairs_clean),
            "n_pairs_validated": len(results),
            "source": "find_pairs_without_circularity(min_count=3, min_score=0.35)",
            "max_notices_per_pair": MAX_NOTICES_PER_PAIR,
            "api_delay_seconds": API_DELAY,
            "api_endpoint": TED_SEARCH_URL,
        },
        "summary": {},
        "pairs": results,
    }

    # Zusammenfassung berechnen
    classifications = [r["classification"] for r in results]
    class_counts = {}
    for c in classifications:
        class_counts[c] = class_counts.get(c, 0) + 1
    output["summary"] = {
        "classification_counts": class_counts,
        "avg_framework_rate": round(
            float(np.mean([r["framework_rate"] for r in results])), 3
        ),
        "avg_api_success_rate": round(
            float(np.mean([
                r["n_api_checked"] / r["n_api_requested"]
                if r["n_api_requested"] > 0 else 0
                for r in results
            ])), 3,
        ),
        "total_api_calls": sum(r["n_api_requested"] for r in results),
        "total_api_success": sum(r["n_api_checked"] for r in results),
    }

    # JSON speichern
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2, default=str)
    logger.info("Ergebnisse gespeichert: %s", OUTPUT_PATH)

    # Zusammenfassung auf stdout (ASCII-safe)
    print("\n" + "=" * 70)
    print("ZUSAMMENFASSUNG: Top-20 Buyer-Supplier-Paare (TED-Validierung)")
    print("=" * 70)
    print(f"Paare validiert: {len(results)}")
    print(
        f"API-Calls: {output['summary']['total_api_success']}"
        f"/{output['summary']['total_api_calls']} erfolgreich"
    )
    print(f"Durchschnittliche Rahmenvertragsrate: {output['summary']['avg_framework_rate']:.1%}")
    print()
    print("Klassifikation:")
    for cls, count in sorted(class_counts.items(), key=lambda x: -x[1]):
        print(f"  {cls:20s}: {count}")
    print()
    print("Details pro Paar:")
    print("-" * 70)
    for r in results:
        buyer_short = r["buyer"][:35].encode("ascii", "replace").decode()
        supplier_short = r["supplier"][:25].encode("ascii", "replace").decode()
        print(f"  {buyer_short:35s} <> {supplier_short:25s}")
        offers_str = f"{r['mean_offers']:.1f}" if r["mean_offers"] else "?"
        print(
            f"    Score={r['mean_score']:.3f}  n={r['n_contracts']}  "
            f"fw={r['framework_rate']:.0%}  offers={offers_str}  "
            f"-> {r['classification']}"
        )
    print("=" * 70)


if __name__ == "__main__":
    main()
