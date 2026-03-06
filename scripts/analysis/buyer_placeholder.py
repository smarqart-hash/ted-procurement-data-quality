"""Buyer-seitige Platzhalter-Analyse in EU-Vergabedaten.

Berechnet Platzhalter-Raten pro Auftraggeber (Buyer), misst Konzentration
der Platzhalter-Last und testet geografische Clusterung via NUTS2.
"""

import numpy as np
import pandas as pd
from scipy import stats


def compute_buyer_placeholder_rates(
    df: pd.DataFrame,
    threshold: float = 100,
    min_contracts: int = 20,
    buyer_col: str = "CAE_NAME",
) -> pd.DataFrame:
    """Berechnet Platzhalter-Raten pro Auftraggeber.

    Args:
        df: DataFrame mit VALUE_EURO und buyer_col (+ optional TAL_LOCATION_NUTS)
        threshold: Werte unter diesem Schwellenwert = Platzhalter
        min_contracts: Mindestanzahl Auftraege pro Buyer (Filter)
        buyer_col: Spaltenname fuer Buyer-Identifikation

    Returns:
        DataFrame(buyer, n_contracts, n_placeholder, ph_rate, nuts2),
        sortiert nach ph_rate absteigend
    """
    # Platzhalter-Maske vorbereiten
    is_placeholder = df["VALUE_EURO"] < threshold

    # Aggregation pro Buyer
    agg = (
        df.assign(
            _is_ph=is_placeholder.astype(int)
        )
        .groupby(buyer_col)
        .agg(
            n_contracts=(buyer_col, "count"),
            n_placeholder=("_is_ph", "sum"),
        )
        .reset_index()
        .rename(columns={buyer_col: "buyer"})
    )

    # Platzhalter-Rate berechnen
    agg = agg.assign(
        ph_rate=agg["n_placeholder"] / agg["n_contracts"]
    )

    # Mindest-Auftraege filtern
    agg = agg[agg["n_contracts"] >= min_contracts].copy()

    # NUTS2-Anreicherung: haeufigster NUTS2-Code pro Buyer
    if "TAL_LOCATION_NUTS" in df.columns:
        nuts2_map = (
            df[df[buyer_col].isin(agg["buyer"])]
            .assign(_nuts2=df["TAL_LOCATION_NUTS"].str[:3])
            .groupby(buyer_col)["_nuts2"]
            .agg(lambda x: x.mode().iloc[0] if len(x.dropna()) > 0 else np.nan)
            .reset_index()
            .rename(columns={buyer_col: "buyer", "_nuts2": "nuts2"})
        )
        agg = agg.merge(nuts2_map, on="buyer", how="left")
    else:
        agg = agg.assign(nuts2=np.nan)

    # Nach ph_rate absteigend sortieren
    result = (
        agg[["buyer", "n_contracts", "n_placeholder", "ph_rate", "nuts2"]]
        .sort_values("ph_rate", ascending=False)
        .reset_index(drop=True)
    )

    return result


def compute_placeholder_concentration(
    buyer_rates: pd.DataFrame,
    normalize_by: str = "absolute",
) -> dict:
    """Berechnet HHI der Platzhalter-Last und Top-20-Anteil.

    Misst, wie konzentriert die Platzhalter-Last auf wenige Buyer ist.

    Zwei Modi (Adversarial Fix: "absolute" misst Buyer-Groesse, "rate" misst PH-Rate):
    - "absolute": Anteil_i = n_placeholder_i / sum(n_placeholder)
    - "rate": Anteil_i = ph_rate_i / sum(ph_rate)
    - "both": Gibt beide HHI-Werte zurueck (hhi_absolute + hhi_rate)

    Args:
        buyer_rates: DataFrame aus compute_buyer_placeholder_rates()
        normalize_by: "absolute", "rate" oder "both"

    Returns:
        dict(hhi, top_20_share, n_buyers_total, n_buyers_with_ph,
             [hhi_absolute, hhi_rate bei normalize_by="both"])
    """
    total_ph = int(buyer_rates["n_placeholder"].sum())
    n_buyers_total = len(buyer_rates)
    n_buyers_with_ph = int((buyer_rates["n_placeholder"] > 0).sum())

    if total_ph == 0 and normalize_by != "rate":
        return {
            "hhi": 0.0,
            "top_20_share": 0.0,
            "n_buyers_total": n_buyers_total,
            "n_buyers_with_ph": n_buyers_with_ph,
        }

    # HHI nach Modus berechnen
    if normalize_by == "absolute":
        shares = buyer_rates["n_placeholder"] / total_ph
        hhi = float((shares ** 2).sum())
    elif normalize_by == "rate":
        total_rate = buyer_rates["ph_rate"].sum()
        if total_rate == 0:
            hhi = 0.0
        else:
            shares = buyer_rates["ph_rate"] / total_rate
            hhi = float((shares ** 2).sum())
    elif normalize_by == "both":
        # Absolute HHI
        shares_abs = buyer_rates["n_placeholder"] / total_ph if total_ph > 0 else buyer_rates["n_placeholder"] * 0
        hhi_absolute = float((shares_abs ** 2).sum())

        # Rate HHI
        total_rate = buyer_rates["ph_rate"].sum()
        if total_rate == 0:
            hhi_rate = 0.0
        else:
            shares_rate = buyer_rates["ph_rate"] / total_rate
            hhi_rate = float((shares_rate ** 2).sum())

        # Top-20 nach n_placeholder
        top20 = buyer_rates.nlargest(20, "n_placeholder")
        top_20_share = float(top20["n_placeholder"].sum() / total_ph) if total_ph > 0 else 0.0

        return {
            "hhi": hhi_absolute,  # Abwaertskompatibel
            "hhi_absolute": hhi_absolute,
            "hhi_rate": hhi_rate,
            "top_20_share": top_20_share,
            "n_buyers_total": n_buyers_total,
            "n_buyers_with_ph": n_buyers_with_ph,
        }
    else:
        raise ValueError(f"normalize_by muss 'absolute', 'rate' oder 'both' sein, nicht '{normalize_by}'")

    # Top-20 nach n_placeholder
    top20 = buyer_rates.nlargest(20, "n_placeholder")
    top_20_share = float(top20["n_placeholder"].sum() / total_ph) if total_ph > 0 else 0.0

    return {
        "hhi": hhi,
        "top_20_share": top_20_share,
        "n_buyers_total": n_buyers_total,
        "n_buyers_with_ph": n_buyers_with_ph,
    }


def check_buyer_nuts2_clustering(
    buyer_rates: pd.DataFrame,
    top_n: int = 20,
) -> dict:
    """Chi2-Goodness-of-Fit Test: Sind Top-Buyer geografisch geclustert?

    Vergleicht NUTS2-Verteilung der Top-N Buyer (nach ph_rate) mit der
    Gesamtverteilung aller Buyer. Nur NUTS2-Codes mit >=5 erwarteten
    Beobachtungen werden einbezogen (Chi2-Voraussetzung).

    Args:
        buyer_rates: DataFrame aus compute_buyer_placeholder_rates()
        top_n: Anzahl Top-Buyer nach ph_rate

    Returns:
        dict(chi2, p_value, dof, top_distribution, baseline_distribution)
    """
    # NUTS2-Spalte pruefen und NaN entfernen
    valid = buyer_rates.dropna(subset=["nuts2"])

    if len(valid) == 0:
        return {
            "chi2": np.nan,
            "p_value": np.nan,
            "dof": 0,
            "top_distribution": {},
            "baseline_distribution": {},
        }

    # Basis-Verteilung: alle Buyer
    baseline_counts = valid["nuts2"].value_counts()
    baseline_dist = (baseline_counts / baseline_counts.sum()).to_dict()

    # Top-N Buyer
    top_buyers = valid.nlargest(top_n, "ph_rate")
    top_counts = top_buyers["nuts2"].value_counts()
    top_dist = (top_counts / top_counts.sum()).to_dict() if len(top_buyers) > 0 else {}

    # Chi2-Test vorbereiten: nur Kategorien mit >=5 erwarteten Beobachtungen
    n_top = len(top_buyers)
    if n_top == 0:
        return {
            "chi2": np.nan,
            "p_value": np.nan,
            "dof": 0,
            "top_distribution": top_dist,
            "baseline_distribution": baseline_dist,
        }

    # Gemeinsame NUTS2-Codes
    all_nuts2 = set(baseline_counts.index) | set(top_counts.index)

    # Erwartete Haeufigkeiten aus Basis-Verteilung
    observed_vals = []
    expected_vals = []
    for nuts in sorted(all_nuts2):
        baseline_prop = baseline_counts.get(nuts, 0) / baseline_counts.sum()
        expected = n_top * baseline_prop
        # Chi2-Voraussetzung: erwartete >= 5
        if expected >= 5:
            observed_vals.append(top_counts.get(nuts, 0))
            expected_vals.append(expected)

    # Zu wenige Kategorien fuer Chi2-Test
    if len(observed_vals) < 2:
        return {
            "chi2": np.nan,
            "p_value": np.nan,
            "dof": max(0, len(observed_vals) - 1),
            "top_distribution": top_dist,
            "baseline_distribution": baseline_dist,
        }

    chi2_stat, p_value = stats.chisquare(
        f_obs=observed_vals,
        f_exp=expected_vals,
    )

    return {
        "chi2": float(chi2_stat),
        "p_value": float(p_value),
        "dof": len(observed_vals) - 1,
        "top_distribution": top_dist,
        "baseline_distribution": baseline_dist,
    }
