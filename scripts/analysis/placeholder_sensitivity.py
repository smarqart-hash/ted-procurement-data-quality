"""Schwellenwert-Sensitivitaetsanalyse fuer Platzhalter-Filter.

Berechnet Auswirkung verschiedener VALUE_EURO-Cutoffs (<1, <10, <100, <1000)
auf Platzhalter-Rate und Bimodalitaet. Schliesst Flanke 7 des Paper-Reviews:
"Der 100-EUR-Threshold ist willkuerlich."
"""

import pandas as pd


def run_value_threshold_sensitivity(
    df: pd.DataFrame,
    thresholds: list[int] | None = None,
) -> pd.DataFrame:
    """Berechnet PH-Metriken fuer verschiedene Schwellenwerte.

    Args:
        df: DataFrame mit VALUE_EURO Spalte
        thresholds: Schwellenwerte in EUR (Standard: [1, 10, 100, 1000])

    Returns:
        DataFrame mit Spalten: threshold, n_affected, pct_affected, pct_bimodal
    """
    if thresholds is None:
        thresholds = [1, 10, 100, 1000]

    total = len(df)
    rows = []

    for threshold in thresholds:
        if total == 0:
            rows.append({
                "threshold": threshold,
                "n_affected": 0,
                "pct_affected": 0.0,
                "pct_bimodal": 0.0,
            })
            continue

        mask = df["VALUE_EURO"] < threshold
        n_affected = int(mask.sum())
        pct_affected = n_affected / total

        # Bimodalitaet: Anteil exakt 0.01 oder 1.00 unter betroffenen Records
        if n_affected > 0:
            affected = df.loc[mask, "VALUE_EURO"]
            n_bimodal = int(affected.isin([0.01, 1.00]).sum())
            pct_bimodal = n_bimodal / n_affected
        else:
            pct_bimodal = 0.0

        rows.append({
            "threshold": threshold,
            "n_affected": n_affected,
            "pct_affected": pct_affected,
            "pct_bimodal": pct_bimodal,
        })

    return pd.DataFrame(rows)
