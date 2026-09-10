"""Extraktion des OpenTender.eu-Bulk-Exports (DE) auf CPV-45-Tender (Minor Revision R2, R3).

Streamt die NDJSON-Jahresdateien (eine Zeile = ein Tender) und behaelt nur Tender mit
mindestens einem CPV-Code beginnend "45". Je Tender werden Stammdaten, Preise,
Tender-Level-Indikatoren (INTEGRITY_* und ausgewaehlte TRANSPARENCY_*) sowie Lot-Level-
Mittel der INTEGRITY_*-Indikatoren extrahiert. Jede CONTRACT_AWARD-Publikation wird ueber
ihre OJS-Referenz ('2019/S 016-033028') in die TED-CSV-ID ID_NOTICE_CAN uebersetzt; die
Ausgabe ist auf (notice_id, tender) explodiert.

Lizenz OpenTender: CC BY-NC-SA 4.0 (opentender.eu / DIGIWHIST) — nur Validierungszweck,
data_source-Tracking pflicht. Rohdaten werden ausschliesslich gelesen.

Aufruf:
    python scripts/analysis/extract_opentender_de.py \
        --src-dir "C:/Users/stefa/Downloads/data-de-ndjson" --years 2018-2023 \
        --out data/processed/opentender_de_cpv45_2018_2023.parquet
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any, Iterator

import pandas as pd

OJS_REF_RE = re.compile(r"(\d{4})/S\s?(\d{3})-(\d{6})")
CPV45_PREFIX = "45"
# Byte-Vorfilter: ein CPV-Code beginnend "45" serialisiert immer als '"code":"45'.
CPV45_PREFILTER = b'"code":"45'
AWARD_FORM_TYPE = "CONTRACT_AWARD"
NOTICE_FORM_TYPE = "CONTRACT_NOTICE"
STATUS_CALCULATED = "CALCULATED"
HASH_CHUNK_BYTES = 8 * 1024 * 1024

# Tender-Level-Indikatoren: OpenTender-Typ -> Spaltenkurzname
INTEGRITY_SHORT_NAMES: dict[str, str] = {
    "INTEGRITY_SINGLE_BID": "single_bid",
    "INTEGRITY_PROCEDURE_TYPE": "procedure_type",
    "INTEGRITY_ADVERTISEMENT_PERIOD": "advertisement_period",
    "INTEGRITY_CALL_FOR_TENDER_PUBLICATION": "call_for_tender_publication",
    "INTEGRITY_DECISION_PERIOD": "decision_period",
    "INTEGRITY_MULTIPLE_VALID_BIDS": "multiple_valid_bids",
}
TRANSPARENCY_SHORT_NAMES: dict[str, str] = {
    "TRANSPARENCY_VALUE_MISSING": "value_missing",
    "TRANSPARENCY_NUMBER_OF_KEY_MISSING_FIELDS": "key_missing_fields",
}
TENDER_INDICATOR_NAMES: dict[str, str] = {**INTEGRITY_SHORT_NAMES, **TRANSPARENCY_SHORT_NAMES}

PRICE_FIELDS: tuple[str, ...] = ("netAmount", "currency", "netAmountEur")
PRICE_OBJECTS: tuple[str, ...] = ("finalPrice", "estimatedPrice", "digiwhistPrice")


def indicator_value_col(short: str) -> str:
    """Spaltenname fuer den Tender-Level-Wert eines Indikators."""
    return f"ot_{short}_value"


def indicator_status_col(short: str) -> str:
    """Spaltenname fuer den Tender-Level-Status eines Indikators."""
    return f"ot_{short}_status"


def lot_mean_col(short: str) -> str:
    """Spaltenname fuer das Lot-Level-Mittel eines INTEGRITY-Indikators."""
    return f"ot_lot_mean_{short}"


def price_col(obj_name: str, field: str) -> str:
    """'finalPrice', 'netAmountEur' -> 'final_price_net_amount_eur'."""
    snake_obj = re.sub(r"(?<!^)(?=[A-Z])", "_", obj_name).lower()
    snake_field = re.sub(r"(?<!^)(?=[A-Z])", "_", field).lower()
    return f"{snake_obj}_{snake_field}"


def ojs_to_notice_id(ojs_ref: str) -> int:
    """'2019/S 001-000081' -> 201981.

    TED-CSV ID_NOTICE_CAN = Jahr + Laufnummer ohne fuehrende Nullen
    (TED_NOTICE_URL enthaelt dieselbe Nummer als 'NOTICE:81-2019').

    Raises:
        ValueError: wenn der String kein OJS-Format hat.
    """
    match = OJS_REF_RE.fullmatch(ojs_ref.strip())
    if match is None:
        raise ValueError(f"Kein OJS-Format: {ojs_ref!r}")
    year, _issue, number = match.groups()
    return int(f"{year}{int(number)}")


def parse_years(spec: str) -> list[int]:
    """'2018-2023' oder '2019,2021' -> sortierte Jahresliste."""
    years: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            start, end = part.split("-", 1)
            years.update(range(int(start), int(end) + 1))
        elif part:
            years.add(int(part))
    if not years:
        raise ValueError(f"Keine Jahre in {spec!r}")
    return sorted(years)


def sha256_file(path: Path) -> str:
    """SHA-256 einer Datei, chunked."""
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(HASH_CHUNK_BYTES), b""):
            digest.update(chunk)
    return digest.hexdigest()


def has_cpv45(record: dict[str, Any]) -> bool:
    """True, wenn mindestens ein CPV-Code des Tenders mit '45' beginnt."""
    cpvs = record.get("cpvs")
    if not isinstance(cpvs, list):
        return False
    return any(
        isinstance(cpv, dict) and str(cpv.get("code", "")).startswith(CPV45_PREFIX) for cpv in cpvs
    )


def iter_cpv45_records(path: Path) -> Iterator[dict[str, Any]]:
    """Streamt die NDJSON-Datei und liefert nur CPV-45-Tender.

    Zeilen ohne den Byte-Vorfilter werden ohne JSON-Parsing uebersprungen; der exakte
    CPV-Check erfolgt nach dem Parsen. Ungueltiges JSON bricht hart ab.
    """
    with path.open("rb") as fh:
        for line_no, raw in enumerate(fh, start=1):
            if CPV45_PREFILTER not in raw:
                continue
            stripped = raw.strip()
            if not stripped:
                continue
            try:
                record = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path.name} Zeile {line_no}: ungueltiges JSON ({exc})") from exc
            if not isinstance(record, dict):
                raise ValueError(f"{path.name} Zeile {line_no}: Record ist kein Objekt")
            if has_cpv45(record):
                yield record


def main_cpv(record: dict[str, Any]) -> str | None:
    """Haupt-CPV (isMain), sonst erster CPV-Code."""
    cpvs = record.get("cpvs")
    if not isinstance(cpvs, list) or not cpvs:
        return None
    for cpv in cpvs:
        if isinstance(cpv, dict) and cpv.get("isMain") is True:
            return str(cpv.get("code"))
    first = cpvs[0]
    return str(first.get("code")) if isinstance(first, dict) else None


def flatten_price(record: dict[str, Any], obj_name: str) -> dict[str, Any]:
    """netAmount / currency / netAmountEur eines Preis-Objekts als flache Spalten."""
    obj = record.get(obj_name)
    result: dict[str, Any] = {}
    for field in PRICE_FIELDS:
        value = obj.get(field) if isinstance(obj, dict) else None
        if field != "currency" and value is not None:
            value = float(value)
        result[price_col(obj_name, field)] = value
    return result


def tender_indicator_columns(indicators: Any) -> dict[str, Any]:
    """Tender-Level-Indikatoren (value + status) als Spalten; fehlend -> None."""
    result: dict[str, Any] = {}
    for short in TENDER_INDICATOR_NAMES.values():
        result[indicator_value_col(short)] = None
        result[indicator_status_col(short)] = None
    if not isinstance(indicators, list):
        return result
    for ind in indicators:
        if not isinstance(ind, dict):
            continue
        short = TENDER_INDICATOR_NAMES.get(str(ind.get("type")))
        if short is None:
            continue
        value = ind.get("value")
        result[indicator_value_col(short)] = None if value is None else float(value)
        status = ind.get("status")
        result[indicator_status_col(short)] = None if status is None else str(status)
    return result


def lot_mean_columns(lots: Any) -> dict[str, float | None]:
    """Mittel der Lot-Level-INTEGRITY-Indikatoren (nur status CALCULATED, value != null)."""
    sums: dict[str, float] = {short: 0.0 for short in INTEGRITY_SHORT_NAMES.values()}
    counts: dict[str, int] = {short: 0 for short in INTEGRITY_SHORT_NAMES.values()}
    if isinstance(lots, list):
        for lot in lots:
            if not isinstance(lot, dict):
                continue
            for ind in lot.get("indicators") or []:
                if not isinstance(ind, dict):
                    continue
                short = INTEGRITY_SHORT_NAMES.get(str(ind.get("type")))
                value = ind.get("value")
                if short is None or value is None or ind.get("status") != STATUS_CALCULATED:
                    continue
                sums[short] += float(value)
                counts[short] += 1
    return {
        lot_mean_col(short): (sums[short] / counts[short] if counts[short] else None)
        for short in INTEGRITY_SHORT_NAMES.values()
    }


def lot_summary(lots: Any) -> dict[str, Any]:
    """Anzahl Lots, Summe/Min bidsCount, Anzahl Lots mit bidsCount, fruehestes Award-Datum."""
    n_lots = 0
    bids_sum = 0
    bids_min: int | None = None
    n_with_bids = 0
    award_dates: list[str] = []
    if isinstance(lots, list):
        for lot in lots:
            if not isinstance(lot, dict):
                continue
            n_lots += 1
            bids = lot.get("bidsCount")
            if bids is not None:
                bids = int(bids)
                n_with_bids += 1
                bids_sum += bids
                bids_min = bids if bids_min is None else min(bids_min, bids)
            award_date = lot.get("awardDecisionDate")
            if isinstance(award_date, str) and award_date:
                award_dates.append(award_date)
    return {
        "n_lots": n_lots,
        "n_lots_with_bids_count": n_with_bids,
        "bids_count_sum": bids_sum if n_with_bids else None,
        "bids_count_min": bids_min,
        "lot_award_decision_date_min": min(award_dates) if award_dates else None,
    }


def publication_summary(publications: Any) -> dict[str, Any]:
    """Award-Notice-IDs (aus CONTRACT_AWARD-sourceIds) und Publikationszaehler.

    sourceIds ohne OJS-Format werden gezaehlt (n_award_refs_unparsed), nicht verworfen
    als Fehler — sie stammen aus Nicht-TED-Quellen.
    """
    notice_ids: list[int] = []
    n_award = 0
    n_notice = 0
    n_unparsed = 0
    award_dates: list[str] = []
    notice_dates: list[str] = []
    if isinstance(publications, list):
        for pub in publications:
            if not isinstance(pub, dict):
                continue
            form_type = pub.get("formType")
            pub_date = pub.get("publicationDate")
            if form_type == NOTICE_FORM_TYPE:
                n_notice += 1
                if isinstance(pub_date, str) and pub_date:
                    notice_dates.append(pub_date)
            if form_type != AWARD_FORM_TYPE:
                continue
            n_award += 1
            if isinstance(pub_date, str) and pub_date:
                award_dates.append(pub_date)
            source_id = pub.get("sourceId")
            if not isinstance(source_id, str) or OJS_REF_RE.fullmatch(source_id.strip()) is None:
                n_unparsed += 1
                continue
            notice_id = ojs_to_notice_id(source_id)
            if notice_id not in notice_ids:
                notice_ids.append(notice_id)
    return {
        "notice_ids": notice_ids,
        "n_pub_contract_award": n_award,
        "n_pub_contract_notice": n_notice,
        "n_award_refs_unparsed": n_unparsed,
        "first_contract_award_date": min(award_dates) if award_dates else None,
        "first_contract_notice_date": min(notice_dates) if notice_dates else None,
    }


def extract_tender(record: dict[str, Any], source_year: int) -> dict[str, Any]:
    """Flache Tender-Zeile (notice_ids als Liste, noch nicht explodiert)."""
    row: dict[str, Any] = {
        "persistent_id": record.get("persistentId"),
        "source_file_year": source_year,
        "tender_year": record.get("tenderYear"),
        "procedure_type": record.get("procedureType"),
        "national_procedure_type": record.get("nationalProcedureType"),
        "is_awarded": record.get("isAwarded"),
        "cpv_main": main_cpv(record),
        "bid_deadline": record.get("bidDeadline"),
        "has_tender_indicators": isinstance(record.get("indicators"), list)
        and len(record["indicators"]) > 0,
    }
    row.update(publication_summary(record.get("publications")))
    row.update(lot_summary(record.get("lots")))
    for obj_name in PRICE_OBJECTS:
        row.update(flatten_price(record, obj_name))
    row.update(tender_indicator_columns(record.get("indicators")))
    row.update(lot_mean_columns(record.get("lots")))
    return row


def explode_notice_ids(tender_rows: list[dict[str, Any]]) -> pd.DataFrame:
    """Eine Zeile je (notice_id, tender); Tender ohne Award-Referenz entfallen."""
    exploded: list[dict[str, Any]] = []
    for row in tender_rows:
        for notice_id in row["notice_ids"]:
            flat = {k: v for k, v in row.items() if k != "notice_ids"}
            flat["notice_id"] = int(notice_id)
            exploded.append(flat)
    if not exploded:
        return pd.DataFrame(columns=["notice_id"])
    df = pd.DataFrame(exploded)
    df["notice_id"] = df["notice_id"].astype("int64")
    # Explizite Dtypes: Spalten, die komplett None sind, wuerden sonst 'object' bleiben
    float_cols = [
        *[indicator_value_col(s) for s in TENDER_INDICATOR_NAMES.values()],
        *[lot_mean_col(s) for s in INTEGRITY_SHORT_NAMES.values()],
        *[price_col(o, f) for o in PRICE_OBJECTS for f in PRICE_FIELDS if f != "currency"],
        "bids_count_sum",
        "bids_count_min",
    ]
    for col in float_cols:
        df[col] = pd.to_numeric(df[col], errors="raise").astype("float64")
    df["is_awarded"] = df["is_awarded"].astype("boolean")
    ordered = ["notice_id", *[c for c in df.columns if c != "notice_id"]]
    return df[ordered].reset_index(drop=True)


def extract_year_file(path: Path, source_year: int) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Alle CPV-45-Tender einer Jahresdatei plus Zaehlstatistik."""
    rows: list[dict[str, Any]] = []
    stats: Counter[str] = Counter()
    for record in iter_cpv45_records(path):
        stats["n_cpv45_tenders"] += 1
        row = extract_tender(record, source_year)
        if row["has_tender_indicators"]:
            stats["n_cpv45_with_tender_indicators"] += 1
        if row["notice_ids"]:
            stats["n_cpv45_with_award_notice_id"] += 1
            stats["n_notice_id_rows"] += len(row["notice_ids"])
        stats["n_award_refs_unparsed"] += row["n_award_refs_unparsed"]
        rows.append(row)
    return rows, dict(stats)


def run_extraction(src_dir: Path, years: list[int], out: Path, zip_path: Path | None) -> dict:
    """Vollstaendiger Lauf: Streaming, Explosion, Parquet + Meta-JSON."""
    started = time.monotonic()
    all_rows: list[dict[str, Any]] = []
    per_year: dict[str, dict[str, int]] = {}
    checksums: dict[str, str] = {}
    for year in years:
        path = src_dir / f"data-de-{year}.ndjson"
        if not path.exists():
            raise FileNotFoundError(f"Quelldatei fehlt: {path}")
        year_started = time.monotonic()
        rows, stats = extract_year_file(path, year)
        stats["elapsed_s"] = int(round(time.monotonic() - year_started))
        stats["file_bytes"] = path.stat().st_size
        per_year[str(year)] = stats
        all_rows.extend(rows)
        print(f"  {path.name}: {stats}", file=sys.stderr)
        checksums[path.name] = sha256_file(path)
    if zip_path is not None:
        if not zip_path.exists():
            raise FileNotFoundError(f"ZIP fehlt: {zip_path}")
        checksums[zip_path.name] = sha256_file(zip_path)

    df = explode_notice_ids(all_rows)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out, index=False)

    meta = {
        "source_dir": str(src_dir),
        "years": years,
        "out": str(out),
        "n_rows_exploded": int(len(df)),
        "n_distinct_notice_ids": int(df["notice_id"].nunique()) if len(df) else 0,
        "n_distinct_tenders": int(df["persistent_id"].nunique()) if len(df) else 0,
        "per_year": per_year,
        "sha256": checksums,
        "elapsed_s": round(time.monotonic() - started, 1),
        "license": "OpenTender.eu / DIGIWHIST, CC BY-NC-SA 4.0 — nur Validierungszweck",
    }
    meta_path = out.with_suffix(".meta.json")
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return meta


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--src-dir", type=Path, required=True, help="Ordner mit data-de-<JAHR>.ndjson"
    )
    parser.add_argument("--years", default="2018-2023", help="z.B. 2018-2023 oder 2019,2021")
    parser.add_argument("--out", type=Path, required=True, help="Ziel-Parquet")
    parser.add_argument(
        "--zip", type=Path, default=None, help="Optional: Original-ZIP fuer SHA-256"
    )
    args = parser.parse_args()

    meta = run_extraction(args.src_dir, parse_years(args.years), args.out, args.zip)
    print(json.dumps({k: v for k, v in meta.items() if k != "sha256"}, indent=2))
    for name, digest in meta["sha256"].items():
        print(f"{digest}  {name}")


if __name__ == "__main__":
    main()
