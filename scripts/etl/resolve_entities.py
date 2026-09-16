"""Entity Resolution Pipeline: Dedupliziert Buyer/Supplier Namen.

Verwendung:
    python scripts/etl/resolve_entities.py
"""

import hashlib
import sys
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd  # noqa: E402

from scripts.utils.entity_resolution import cluster_names  # noqa: E402

CLEAN_PATH = PROJECT_ROOT / "data" / "processed" / "ted_cpv45_de_2018_2023_clean.parquet"
BUYER_MAPPING_PATH = PROJECT_ROOT / "data" / "processed" / "entity_mapping_buyers.parquet"
SUPPLIER_MAPPING_PATH = PROJECT_ROOT / "data" / "processed" / "entity_mapping_suppliers.parquet"


@dataclass
class EntityResolutionResult:
    """Ergebnis der Entity Resolution."""

    mapping: pd.DataFrame  # Spalten: raw_name, canonical_name, canonical_id
    n_input: int
    n_clusters: int
    reduction_pct: float


def _build_mapping(cluster_result, entity_type: str) -> pd.DataFrame:
    """Baut Mapping-DataFrame aus ClusterResult."""
    rows = []
    for canonical, variants in cluster_result.clusters.items():
        canonical_id = hashlib.sha256(f"{entity_type}:{canonical}".encode()).hexdigest()[:16]
        for variant in variants:
            rows.append(
                {
                    "raw_name": variant,
                    "canonical_name": canonical,
                    "canonical_id": canonical_id,
                }
            )
    return pd.DataFrame(rows)


def resolve_buyers(
    df: pd.DataFrame,
    threshold: int = 85,
) -> EntityResolutionResult:
    """Dedupliziert Auftraggeber-Namen (CAE_NAME)."""
    unique_names = df["CAE_NAME"].dropna().unique().tolist()
    result = cluster_names(unique_names, threshold=threshold)
    mapping = _build_mapping(result, "buyer")

    return EntityResolutionResult(
        mapping=mapping,
        n_input=result.n_input,
        n_clusters=result.n_clusters,
        reduction_pct=round(1 - result.n_clusters / max(result.n_input, 1), 3),
    )


def resolve_suppliers(
    df: pd.DataFrame,
    threshold: int = 85,
) -> EntityResolutionResult:
    """Dedupliziert Auftragnehmer-Namen (WIN_NAME)."""
    unique_names = df["WIN_NAME"].dropna().unique().tolist()
    result = cluster_names(unique_names, threshold=threshold)
    mapping = _build_mapping(result, "supplier")

    return EntityResolutionResult(
        mapping=mapping,
        n_input=result.n_input,
        n_clusters=result.n_clusters,
        reduction_pct=round(1 - result.n_clusters / max(result.n_input, 1), 3),
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Entity resolution for buyer and supplier names.")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=BUYER_MAPPING_PATH.parent,
        help="Output directory (default data/processed; use a separate directory to keep the "
        "published mappings untouched)",
    )
    args = parser.parse_args()
    BUYER_MAPPING_PATH = args.out_dir / BUYER_MAPPING_PATH.name
    SUPPLIER_MAPPING_PATH = args.out_dir / SUPPLIER_MAPPING_PATH.name

    print(f"Lade {CLEAN_PATH}...")
    df = pd.read_parquet(CLEAN_PATH)

    print("\n=== Buyer Entity Resolution ===")
    buyer_result = resolve_buyers(df, threshold=85)
    print(f"  Input: {buyer_result.n_input:,} einzigartige Namen")
    print(f"  Cluster: {buyer_result.n_clusters:,}")
    print(f"  Reduktion: {buyer_result.reduction_pct:.1%}")
    BUYER_MAPPING_PATH.parent.mkdir(parents=True, exist_ok=True)
    buyer_result.mapping.to_parquet(BUYER_MAPPING_PATH, index=False)
    print(f"  Gespeichert: {BUYER_MAPPING_PATH}")

    print("\n=== Supplier Entity Resolution ===")
    supplier_result = resolve_suppliers(df, threshold=85)
    print(f"  Input: {supplier_result.n_input:,} einzigartige Namen")
    print(f"  Cluster: {supplier_result.n_clusters:,}")
    print(f"  Reduktion: {supplier_result.reduction_pct:.1%}")
    supplier_result.mapping.to_parquet(SUPPLIER_MAPPING_PATH, index=False)
    print(f"  Gespeichert: {SUPPLIER_MAPPING_PATH}")
