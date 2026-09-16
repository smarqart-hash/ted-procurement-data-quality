"""Publish contact-redacted entity mappings for the replication package.

Reads the full entity mappings written by scripts/etl/resolve_entities.py and writes
versions whose name strings carry no e-mail addresses, phone numbers or contact
persons (see scripts/utils/redact_contacts.py). Cluster membership is preserved for
every raw name whose redacted form is unambiguous; canonical labels that collide after
redaction receive a short canonical_id suffix so that distinct clusters keep distinct
labels. Raw names whose redacted form would map to more than one cluster are dropped
from the published mapping (the lookup then falls back to the original name); the
script reports how many rows this affects.

Usage:
    python -m scripts.etl.publish_entity_mappings \
        --buyers data/processed/entity_mapping_buyers_full.parquet \
        --suppliers data/processed/entity_mapping_suppliers_full.parquet \
        --out-dir data/processed
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.utils.redact_contacts import (  # noqa: E402
    contains_contact_details,
    redact_contact_details,
)


def redact_mapping(mapping: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Return the redacted mapping and a small report."""
    df = mapping.copy()
    df["raw_name"] = df["raw_name"].map(redact_contact_details)
    df["canonical_name"] = df["canonical_name"].map(redact_contact_details)

    # Canonical labels must stay unique per cluster after redaction.
    label_ids = df.groupby("canonical_name")["canonical_id"].nunique()
    colliding = set(label_ids[label_ids > 1].index)
    mask = df["canonical_name"].isin(list(colliding))
    df.loc[mask, "canonical_name"] = (
        df.loc[mask, "canonical_name"] + " [" + df.loc[mask, "canonical_id"].str[:6] + "]"
    )

    # A redacted raw name that points to more than one cluster cannot be resolved
    # without the original string; drop those rows (lookup falls back to the raw name).
    key_ids = df.groupby("raw_name")["canonical_id"].nunique()
    ambiguous = set(key_ids[key_ids > 1].index)
    n_ambiguous_rows = int(df["raw_name"].isin(list(ambiguous)).sum())
    df = df[~df["raw_name"].isin(list(ambiguous))].drop_duplicates(["raw_name", "canonical_id"])

    leftover = int(df["raw_name"].map(contains_contact_details).sum())
    leftover += int(df["canonical_name"].map(contains_contact_details).sum())
    report = {
        "rows_in": len(mapping),
        "rows_out": len(df),
        "raw_redacted": int(
            (mapping["raw_name"].map(redact_contact_details) != mapping["raw_name"]).sum()
        ),
        "label_collisions": len(colliding),
        "ambiguous_keys": len(ambiguous),
        "ambiguous_rows_dropped": n_ambiguous_rows,
        "leftover_contact_details": leftover,
    }
    return df.reset_index(drop=True), report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--buyers", type=Path, required=True)
    parser.add_argument("--suppliers", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, default=PROJECT_ROOT / "data" / "processed")
    args = parser.parse_args()

    for label, src in (("buyers", args.buyers), ("suppliers", args.suppliers)):
        mapping = pd.read_parquet(src)
        redacted, report = redact_mapping(mapping)
        if report["leftover_contact_details"]:
            raise SystemExit(f"{label}: contact details left after redaction: {report}")
        out = args.out_dir / f"entity_mapping_{label}.parquet"
        out.parent.mkdir(parents=True, exist_ok=True)
        redacted.to_parquet(out, index=False)
        print(f"{label}: {report} -> {out}")


if __name__ == "__main__":
    main()
