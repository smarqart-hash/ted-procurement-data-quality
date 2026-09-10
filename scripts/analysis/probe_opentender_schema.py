"""Schema-Sonde fuer den OpenTender.eu-Bulk-Export (Deutschland).

Streamt eine NDJSON-Datei (optional gzip) zeilenweise und zaehlt, ohne den
gesamten Datensatz in den Speicher zu laden:

- vollstaendige Pfadstruktur der ersten N Records
- Records gesamt, Records mit Indikator-Feldern und Indikator-Typen
- Records mit TED-Referenz (Pfade + Beispielwerte)
- Verteilung des Publikationsjahres
- Records mit CPV beginnend "45"
- Aggregationsebene (lots[] / bids[])
- optionales Probematching von TED-Referenzen gegen das TED-Parquet

Reine Sichtung; keine Analyse. Lizenz OpenTender: CC BY-NC-SA 4.0 -> nur
nicht-kommerzielle Nutzung, data_source-Tracking pflicht.

Aufruf:
    python scripts/analysis/probe_opentender_schema.py \
        --path data/raw/opentender/data-de.ndjson.gz --limit 200000 \
        --ted-parquet data/processed/ted_cpv45_de_2018_2023_clean.parquet
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterator

INDICATOR_KEY_RE = re.compile(r"indicator|integrity|\bcri\b|score", re.IGNORECASE)
TED_KEY_RE = re.compile(
    r"sourceId|source$|humanReadableUrl|sourceTenderId|relatedProcess|ojs",
    re.IGNORECASE,
)
CPV_KEY_RE = re.compile(r"cpv", re.IGNORECASE)
DATE_KEY_RE = re.compile(r"publicationDate|awardDecisionDate|created", re.IGNORECASE)
OJS_REF_RE = re.compile(r"(\d{4})/S\s?(\d{3})-(\d{6})")
MAX_EXAMPLES = 5


def open_stream(path: Path):
    """Oeffnet NDJSON plain oder gzip als Textstrom."""
    if path.suffix == ".gz":
        return gzip.open(path, "rt", encoding="utf-8")
    return path.open("r", encoding="utf-8")


def iter_records(path: Path, limit: int | None) -> Iterator[dict[str, Any]]:
    """Liefert Records zeilenweise; bricht bei ungueltigem JSON hart ab."""
    with open_stream(path) as fh:
        for line_no, line in enumerate(fh, start=1):
            if limit is not None and line_no > limit:
                return
            stripped = line.strip().rstrip(",")
            if not stripped or stripped in ("[", "]"):
                continue
            try:
                record = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Zeile {line_no}: ungueltiges JSON ({exc})") from exc
            if not isinstance(record, dict):
                raise ValueError(f"Zeile {line_no}: Record ist kein Objekt")
            yield record


def walk(obj: Any, prefix: str = "") -> Iterator[tuple[str, Any]]:
    """Liefert (pfad, wert) fuer alle Blaetter; Listen werden als [] notiert."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            yield from walk(value, f"{prefix}.{key}" if prefix else key)
    elif isinstance(obj, list):
        for item in obj:
            yield from walk(item, f"{prefix}[]")
    else:
        yield prefix, obj


def describe_structure(record: dict[str, Any]) -> dict[str, str]:
    """Pfad -> Typname fuer die vollstaendige Struktur eines Records."""
    structure: dict[str, str] = {}
    for path, value in walk(record):
        structure.setdefault(path, type(value).__name__)
    return structure


def extract_year(value: Any) -> str | None:
    """Erste vier Ziffern eines Datumsstrings als Jahr."""
    if isinstance(value, str) and len(value) >= 4 and value[:4].isdigit():
        return value[:4]
    return None


def probe(path: Path, limit: int | None, n_structure: int) -> dict[str, Any]:
    """Streaming-Zaehlung ueber die Datei; gibt Zusammenfassung zurueck."""
    total = 0
    with_indicators = 0
    with_ted_ref = 0
    with_cpv45 = 0
    with_lots = 0
    with_bids = 0
    indicator_types: Counter[str] = Counter()
    indicator_paths: Counter[str] = Counter()
    ted_paths: Counter[str] = Counter()
    ted_examples: dict[str, list[str]] = defaultdict(list)
    ojs_refs: list[str] = []
    year_dist: Counter[str] = Counter()
    year_path_used: Counter[str] = Counter()
    top_level_keys: Counter[str] = Counter()
    structures: list[dict[str, str]] = []
    started = time.monotonic()

    for record in iter_records(path, limit):
        total += 1
        top_level_keys.update(record.keys())
        if len(structures) < n_structure:
            structures.append(describe_structure(record))
        lots = record.get("lots")
        if isinstance(lots, list) and lots:
            with_lots += 1
            if any(isinstance(lot, dict) and lot.get("bids") for lot in lots):
                with_bids += 1

        has_indicator = has_ted = has_cpv45 = False
        record_year: str | None = None
        year_path: str | None = None
        for leaf_path, value in walk(record):
            last_key = leaf_path.split(".")[-1].replace("[]", "")
            if INDICATOR_KEY_RE.search(leaf_path):
                has_indicator = True
                indicator_paths[leaf_path] += 1
                if (
                    last_key == "type"
                    and isinstance(value, str)
                    and "indicator" in leaf_path.lower()
                ):
                    indicator_types[value] += 1
            if isinstance(value, str):
                # TED-Referenz: OJS-Nummer, TED-URL oder "TED" in einem Quell-Feld
                is_ted_ref = bool(OJS_REF_RE.search(value)) or "ted." in value.lower()
                if not is_ted_ref and TED_KEY_RE.search(last_key):
                    is_ted_ref = "ted" in value.lower()
                if is_ted_ref:
                    has_ted = True
                    ted_paths[leaf_path] += 1
                    if len(ted_examples[leaf_path]) < MAX_EXAMPLES:
                        ted_examples[leaf_path].append(value)
                    match = OJS_REF_RE.search(value)
                    if match and len(ojs_refs) < 200:
                        ojs_refs.append(match.group(0))
                if CPV_KEY_RE.search(leaf_path) and value.startswith("45"):
                    has_cpv45 = True
                if record_year is None and DATE_KEY_RE.search(last_key):
                    record_year = extract_year(value)
                    year_path = leaf_path
        with_indicators += has_indicator
        with_ted_ref += has_ted
        with_cpv45 += has_cpv45
        if record_year is not None:
            year_dist[record_year] += 1
            year_path_used[year_path or "?"] += 1
        if total % 50_000 == 0:
            elapsed = time.monotonic() - started
            print(f"  ... {total} Records, {elapsed:.0f}s", file=sys.stderr)

    return {
        "total": total,
        "limit_hit": limit is not None and total >= limit,
        "elapsed_s": round(time.monotonic() - started, 1),
        "top_level_keys": dict(top_level_keys),
        "structures": structures,
        "with_indicators": with_indicators,
        "indicator_types": dict(indicator_types.most_common()),
        "indicator_paths": dict(indicator_paths.most_common(30)),
        "with_ted_ref": with_ted_ref,
        "ted_paths": dict(ted_paths.most_common(30)),
        "ted_examples": dict(ted_examples),
        "ojs_refs_sample": ojs_refs[:20],
        "year_dist": dict(sorted(year_dist.items())),
        "year_2018_2023": sum(v for k, v in year_dist.items() if "2018" <= k <= "2023"),
        "year_path_used": dict(year_path_used.most_common(5)),
        "with_cpv45": with_cpv45,
        "with_lots": with_lots,
        "with_bids": with_bids,
    }


def ojs_to_notice_id(ojs_ref: str) -> int:
    """'2019/S 001-000081' -> 201981.

    TED-CSV ID_NOTICE_CAN = Jahr + Laufnummer ohne fuehrende Nullen
    (TED_NOTICE_URL enthaelt dieselbe Nummer als 'NOTICE:81-2019').
    """
    match = OJS_REF_RE.fullmatch(ojs_ref.strip())
    if match is None:
        raise ValueError(f"Kein OJS-Format: {ojs_ref!r}")
    year, _issue, number = match.groups()
    return int(f"{year}{int(number)}")


def match_against_ted(ojs_refs: list[str], parquet_path: Path) -> dict[str, Any]:
    """Probematching der OJS-Referenzen gegen ID_NOTICE_CAN im TED-Parquet."""
    import pyarrow.parquet as pq

    table = pq.read_table(parquet_path, columns=["ID_NOTICE_CAN"])
    known = set(table.column("ID_NOTICE_CAN").to_pylist())
    rows = []
    for ref in ojs_refs:
        notice_id = ojs_to_notice_id(ref)
        rows.append({"ojs_ref": ref, "notice_id": notice_id, "found": notice_id in known})
    return {"tested": len(rows), "found": sum(r["found"] for r in rows), "rows": rows}


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--path", type=Path, required=True, help="NDJSON(.gz)-Datei")
    parser.add_argument("--limit", type=int, default=None, help="max. Records (Default: alle)")
    parser.add_argument(
        "--structure-records", type=int, default=3, help="Records fuer Strukturausgabe"
    )
    parser.add_argument(
        "--ted-parquet", type=Path, default=None, help="TED-Parquet fuer Probematching"
    )
    parser.add_argument("--out", type=Path, default=None, help="JSON-Zusammenfassung schreiben")
    args = parser.parse_args()

    if not args.path.exists():
        raise SystemExit(f"Datei fehlt: {args.path}")

    summary = probe(args.path, args.limit, args.structure_records)
    if args.ted_parquet is not None and summary["ojs_refs_sample"]:
        summary["ted_matching"] = match_against_ted(summary["ojs_refs_sample"], args.ted_parquet)

    rendered = json.dumps(summary, indent=2, ensure_ascii=False)
    print(rendered)
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    main()
