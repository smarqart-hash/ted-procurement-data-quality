"""TED API Client: Abruf von Notice-Volltexten fuer Stufe 2a/2b.

TED API v3 Dokumentation: https://api.ted.europa.eu/docs/index.html
Kein API-Key noetig fuer publizierte Notices.
Rate Limit: Fair Use, ~10 req/s empfohlen.
"""
import logging
import re
import time

import requests

logger = logging.getLogger(__name__)

TED_API_BASE = "https://api.ted.europa.eu/v3/notices"
TED_WEB_BASE = "https://ted.europa.eu/en/notice/-/detail"
REQUEST_TIMEOUT = 30
BATCH_DELAY = 0.15  # 150ms zwischen Requests (Fair Use)

# Rahmenvertrags-Signalwoerter (deutsch + englisch)
_FRAMEWORK_PATTERNS = re.compile(
    r"rahmenvereinbarung|rahmenvertrag|framework\s+agreement",
    re.IGNORECASE,
)


def fetch_notice_detail(notice_id: str) -> dict | None:
    """Ruft eine einzelne Notice von der TED API ab.

    Args:
        notice_id: TED Notice-ID (z.B. "2021/S 123-456789" oder "2021-OJS-123")

    Returns:
        JSON-dict der Notice oder None bei Fehler/404
    """
    url = f"{TED_API_BASE}/{notice_id}"
    try:
        resp = requests.get(url, timeout=REQUEST_TIMEOUT)
        if resp.status_code == 200:
            return resp.json()
        logger.warning("TED API %s: HTTP %d", notice_id, resp.status_code)
        return None
    except (requests.Timeout, requests.ConnectionError) as exc:
        logger.warning("TED API %s: %s", notice_id, exc)
        return None


def fetch_notices_batch(
    notice_ids: list[str],
    delay: float = BATCH_DELAY,
) -> dict[str, dict]:
    """Ruft mehrere Notices sequentiell ab (mit Rate Limiting).

    Args:
        notice_ids: Liste von Notice-IDs
        delay: Wartezeit zwischen Requests in Sekunden

    Returns:
        dict: notice_id -> JSON-dict (nur erfolgreiche Abrufe)
    """
    results = {}
    for i, nid in enumerate(notice_ids):
        data = fetch_notice_detail(nid)
        if data is not None:
            results[nid] = data
        if i < len(notice_ids) - 1:
            time.sleep(delay)
    logger.info("TED Batch: %d/%d erfolgreich", len(results), len(notice_ids))
    return results


def extract_notice_text(notice: dict) -> str:
    """Extrahiert lesbaren Text aus einer TED-Notice (Titel, Beschreibung, Lose).

    Args:
        notice: JSON-dict einer Notice

    Returns:
        Zusammengefuegter Text aller relevanten Felder
    """
    parts = []

    # Titel
    for item in notice.get("title", []):
        if isinstance(item, dict) and "text" in item:
            parts.append(item["text"])
        elif isinstance(item, str):
            parts.append(item)

    # Beschreibung
    for item in notice.get("description", []):
        if isinstance(item, dict) and "text" in item:
            parts.append(item["text"])
        elif isinstance(item, str):
            parts.append(item)

    # Lose
    for lot in notice.get("lots", []):
        for item in lot.get("description", []):
            if isinstance(item, dict) and "text" in item:
                parts.append(item["text"])
            elif isinstance(item, str):
                parts.append(item)

    return " ".join(parts)


def check_framework_agreement(notice: dict) -> bool:
    """Prueft ob eine Notice eine Rahmenvereinbarung enthaelt.

    Args:
        notice: JSON-dict einer Notice

    Returns:
        True wenn Rahmenvertrags-Signal gefunden
    """
    text = extract_notice_text(notice)
    return bool(_FRAMEWORK_PATTERNS.search(text))
