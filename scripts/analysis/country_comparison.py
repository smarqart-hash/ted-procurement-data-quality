"""Laendervergleich: Platzhalter-Raten in EU-Vergabedaten.

Berechnet und vergleicht VALUE_EURO-Platzhalter-Raten fuer verschiedene
EU-Laender (CPV 45, 2018-2023) zur Einordnung des deutschen 16,5%-Befunds.
Erweitert um Power-Analyse (MDE) und Wilson-CI fuer Paper-Revision.
"""

import math

import numpy as np
import pandas as pd
from scipy import stats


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


def compute_mde_proportion(
    n: int,
    alpha: float = 0.05,
    power: float = 0.8,
    p0: float = 0.0,
) -> float:
    """Berechnet Minimal Detectable Effect fuer Proportionstest.

    Einseitiger Test: H0: p = p0, H1: p > p0.
    Verwendet exakte Binomial-Power via scipy fuer Zuverlaessigkeit.

    Args:
        n: Stichprobengroesse
        alpha: Signifikanzniveau (Standard: 0.05)
        power: Statistische Power (Standard: 0.80)
        p0: Null-Hypothesen-Proportion (Standard: 0.0)

    Returns:
        MDE als Proportion (z.B. 0.12 = 12%)
    """
    # Kritischer Wert: kleinste k mit P(X >= k | p0) <= alpha
    # Fuer p0=0: k_crit = 1 (1 oder mehr Treffer)
    if p0 == 0:
        k_crit = 1
    else:
        k_crit = stats.binom.isf(alpha, n, p0)

    # MDE finden: kleinstes p1 sodass P(X >= k_crit | p1) >= power
    # Binary search
    lo, hi = p0, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        actual_power = 1 - stats.binom.cdf(k_crit - 1, n, mid)
        if actual_power < power:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1e-8:
            break

    return hi - p0


def compute_wilson_ci(
    k: int,
    n: int,
    confidence: float = 0.95,
) -> tuple[float, float]:
    """Berechnet Wilson-Konfidenzintervall fuer Proportion.

    Args:
        k: Anzahl Treffer (Successes)
        n: Stichprobengroesse
        confidence: Konfidenzniveau (Standard: 0.95)

    Returns:
        Tuple (lower, upper) als Proportionen
    """
    if n == 0:
        return (0.0, 1.0)

    z = stats.norm.ppf(1 - (1 - confidence) / 2)
    p_hat = k / n

    denom = 1 + z**2 / n
    center = (p_hat + z**2 / (2 * n)) / denom
    margin = z * math.sqrt(p_hat * (1 - p_hat) / n + z**2 / (4 * n**2)) / denom

    lower = max(0.0, center - margin)
    upper = min(1.0, center + margin)

    # Floating-Point-Bereinigung: bei 0 Treffern exakt 0.0 zurueckgeben
    if k == 0:
        lower = 0.0
    if k == n:
        upper = 1.0

    return (lower, upper)
