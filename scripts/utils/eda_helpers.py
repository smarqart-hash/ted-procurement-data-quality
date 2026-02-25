"""Hilfsfunktionen fuer explorative Datenanalyse."""
import pandas as pd


def compute_null_matrix(df: pd.DataFrame) -> dict[str, float]:
    """Berechnet Anteil fehlender Werte pro Spalte.

    Returns:
        Dict {spaltenname: null_rate} (0.0 = keine Nulls, 1.0 = alles null)
    """
    if len(df) == 0:
        return {col: 0.0 for col in df.columns}
    return {col: float(df[col].isna().mean()) for col in df.columns}


def compute_yearly_coverage(
    df: pd.DataFrame, value_col: str, year_col: str = "YEAR"
) -> pd.Series:
    """Berechnet Coverage (Nicht-Null-Anteil) eines Feldes pro Jahr.

    Returns:
        pd.Series mit Index=Jahr, Werte=Coverage (0.0-1.0)
    """
    return df.groupby(year_col)[value_col].apply(lambda s: s.notna().mean())


def compute_cpv_distribution(
    df: pd.DataFrame, cpv_col: str = "CPV", prefix_len: int = 5
) -> pd.Series:
    """Zaehlt Records pro CPV-Praefix (z.B. 5-stellig = Division).

    Returns:
        pd.Series sortiert nach Haeufigkeit (absteigend)
    """
    prefixes = df[cpv_col].astype(str).str[:prefix_len]
    return prefixes.value_counts().sort_values(ascending=False)
