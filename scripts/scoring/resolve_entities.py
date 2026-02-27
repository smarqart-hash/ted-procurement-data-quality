"""Entity Resolution fuer Scoring-Pipeline.

Wrapper um scripts.utils.entity_resolution fuer den Scoring-Kontext.
Fuegt CAE_NAME_RESOLVED und WIN_NAME_RESOLVED hinzu.
"""
import pandas as pd

from scripts.utils.entity_resolution import cluster_names


def resolve_scoring_entities(
    df: pd.DataFrame,
    threshold: int = 85,
) -> pd.DataFrame:
    """Fuegt resolved-Spalten fuer CAE_NAME und WIN_NAME hinzu.

    Args:
        df: DataFrame mit CAE_NAME und WIN_NAME Spalten
        threshold: Fuzzy-Matching Schwellenwert (0-100)

    Returns:
        DataFrame mit zusaetzlichen CAE_NAME_RESOLVED und WIN_NAME_RESOLVED Spalten
    """
    result = df.copy()

    for col, resolved_col in [
        ("CAE_NAME", "CAE_NAME_RESOLVED"),
        ("WIN_NAME", "WIN_NAME_RESOLVED"),
    ]:
        if col not in df.columns:
            result[resolved_col] = pd.NA
            continue

        # Nur nicht-null Namen clustern
        mask = df[col].notna()
        names = df.loc[mask, col].tolist()

        if not names:
            result[resolved_col] = pd.NA
            continue

        cluster_result = cluster_names(names, threshold=threshold)

        # Mapping anwenden
        result[resolved_col] = pd.NA
        result.loc[mask, resolved_col] = df.loc[mask, col].map(
            cluster_result.name_to_cluster
        )

    return result
