"""Laendervergleich: Platzhalter-Raten in EU-Vergabedaten.

Berechnet und vergleicht VALUE_EURO-Platzhalter-Raten fuer verschiedene
EU-Laender (CPV 45, 2018-2023) zur Einordnung des deutschen 16,5%-Befunds.
"""

import numpy as np
import pandas as pd


def compute_placeholder_rate(
    df: pd.DataFrame,
    threshold: float = 100,
) -> dict:
    """Berechnet Platzhalter-Rate fuer einen Laender-Datensatz.

    Args:
        df: DataFrame mit VALUE_EURO und ISO_COUNTRY_CODE
        threshold: Werte unter diesem Schwellenwert = Platzhalter

    Returns:
        dict mit country, total_records, n_placeholder, placeholder_rate, n_001, n_100
    """
    country = df["ISO_COUNTRY_CODE"].iloc[0] if len(df) > 0 else "UNKNOWN"
    total = len(df)

    mask_placeholder = df["VALUE_EURO"] < threshold
    n_placeholder = int(mask_placeholder.sum())

    n_001 = int((df["VALUE_EURO"] == 0.01).sum())
    n_100 = int((df["VALUE_EURO"] == 1.00).sum())

    return {
        "country": country,
        "total_records": total,
        "n_placeholder": n_placeholder,
        "placeholder_rate": n_placeholder / total if total > 0 else 0.0,
        "n_001": n_001,
        "n_100": n_100,
    }


def compute_placeholder_patterns(
    df: pd.DataFrame,
    threshold: float = 100,
) -> dict:
    """Detaillierte Platzhalter-Analyse: Lot-Struktur, Exakt-Werte.

    Args:
        df: DataFrame mit VALUE_EURO, LOTS_NUMBER (optional)
        threshold: Platzhalter-Schwellenwert

    Returns:
        dict mit pct_exact_001_or_100, pct_single_lot, value_counts
    """
    placeholders = df[df["VALUE_EURO"] < threshold]
    n_ph = len(placeholders)

    if n_ph == 0:
        return {
            "pct_exact_001_or_100": 0.0,
            "pct_single_lot": 0.0,
            "value_counts": {},
        }

    # Anteil exakt 0.01 oder 1.00
    exact_mask = placeholders["VALUE_EURO"].isin([0.01, 1.00])
    pct_exact = float(exact_mask.sum() / n_ph)

    # Lot-Struktur (wenn vorhanden)
    pct_single_lot = 0.0
    if "LOTS_NUMBER" in placeholders.columns:
        single_lot = placeholders["LOTS_NUMBER"] == 1
        pct_single_lot = float(single_lot.sum() / n_ph) if n_ph > 0 else 0.0

    # Top-5 haeufigste Platzhalter-Werte
    value_counts = (
        placeholders["VALUE_EURO"]
        .value_counts()
        .head(5)
        .to_dict()
    )

    return {
        "pct_exact_001_or_100": pct_exact,
        "pct_single_lot": pct_single_lot,
        "value_counts": value_counts,
    }


def load_ted_country_csv(
    path: str,
    country_code: str,
    cpv_prefix: str = "45",
) -> pd.DataFrame:
    """Laedt TED CSV fuer ein Land und filtert auf CPV 45.

    Args:
        path: Pfad zur CSV/Parquet-Datei
        country_code: ISO-Laendercode (z.B. "FR")
        cpv_prefix: CPV-Praefix-Filter

    Returns:
        Gefilterter DataFrame
    """
    if path.endswith(".parquet"):
        df = pd.read_parquet(path)
    else:
        df = pd.read_csv(path, low_memory=False)

    # Filter: Land + CPV
    if "ISO_COUNTRY_CODE" in df.columns:
        df = df[df["ISO_COUNTRY_CODE"] == country_code]
    if "CPV" in df.columns:
        df = df[df["CPV"].astype(str).str.startswith(cpv_prefix)]

    return df


def compare_countries(
    country_dfs: dict[str, pd.DataFrame],
    threshold: float = 100,
) -> pd.DataFrame:
    """Vergleicht Platzhalter-Raten ueber mehrere Laender.

    Args:
        country_dfs: dict country_code -> DataFrame
        threshold: Platzhalter-Schwellenwert

    Returns:
        DataFrame mit einer Zeile pro Land, sortiert nach placeholder_rate (absteigend)
    """
    rows = []
    for country_code, df in country_dfs.items():
        rate_info = compute_placeholder_rate(df, threshold=threshold)
        pattern_info = compute_placeholder_patterns(df, threshold=threshold)
        rows.append({**rate_info, **pattern_info})

    result = pd.DataFrame(rows)
    if len(result) > 0:
        result = result.sort_values("placeholder_rate", ascending=False).reset_index(drop=True)
    return result
