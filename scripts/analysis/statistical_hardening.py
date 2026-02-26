"""Statistische Haertung: Null-Hypothesen, Multiple Comparisons, Zirkularitaet.

Implementiert die drei kritischen Pruefungen aus dem Adversarial Findings Review
(2026-02-26), die VOR jeder Kommunikation von Findings durchgefuehrt werden muessen:

1. Monte-Carlo-Simulation fuer Splitting-Cluster (Null-Verteilung)
2. Bonferroni/BH-Korrektur fuer regionale Vergleiche
3. Zirkularitaets-bereinigter Score fuer Buyer-Supplier-Paare
"""

import numpy as np
import pandas as pd
from scipy import stats


# --- 1. Monte-Carlo fuer Splitting-Cluster ---


def simulate_splitting_null_distribution(
    meta: pd.DataFrame,
    n_simulations: int = 1000,
    window_days: int = 60,
    proximity_pct: float = 1.3,
    seed: int = 42,
) -> dict:
    """Monte-Carlo-Simulation: Wie viele Splitting-Cluster erwarten wir bei Zufall?

    Permutiert die Zeitstempel innerhalb jeder Buyer+CPV-Gruppe,
    behaelt Auftragswerte und Buyer-Zuordnung bei.
    Zaehlt pro Simulation die Cluster mit Schwellenwert-Naehe.

    Args:
        meta: DataFrame mit CAE_NAME, CPV, VALUE_EURO, DT_DISPATCH, YEAR
        n_simulations: Anzahl Simulationen
        window_days: Zeitfenster fuer Cluster-Bildung (Tage)
        proximity_pct: Max. Abweichung vom Schwellenwert (Prozent)
        seed: Random Seed fuer Reproduzierbarkeit

    Returns:
        Dict mit null_distribution, observed (Platzhalter), p_value, mean, std, percentiles
    """
    rng = np.random.default_rng(seed)

    # EU-Schwellenwerte pro Jahr
    thresholds = {
        2018: 5_548_000, 2019: 5_548_000,
        2020: 5_350_000, 2021: 5_350_000,
        2022: 5_382_000, 2023: 5_382_000,
    }

    # Datenvorbereitung
    df = meta[["CAE_NAME", "CPV", "VALUE_EURO", "DT_DISPATCH", "YEAR"]].copy()
    df["cpv_div"] = df["CPV"].astype(str).str[:5]
    df["dt_parsed"] = pd.to_datetime(df["DT_DISPATCH"], format="%d/%m/%y", errors="coerce")

    # Nur Records mit gueltigem Datum und Wert
    df = df.dropna(subset=["dt_parsed", "VALUE_EURO"])
    df = df[df["VALUE_EURO"] > 0]

    # Gruppen vorbereiten (nur Gruppen mit >= 2 Records)
    groups = []
    for (buyer, cpv_div), group in df.groupby(["CAE_NAME", "cpv_div"]):
        if len(group) < 2:
            continue
        groups.append({
            "buyer": buyer,
            "cpv_div": cpv_div,
            "values": group["VALUE_EURO"].values,
            "dates": group["dt_parsed"].values,
            "years": group["YEAR"].values,
            "n": len(group),
        })

    if not groups:
        return {
            "null_distribution": np.array([]),
            "mean_expected": 0.0,
            "std_expected": 0.0,
            "percentiles": {},
            "n_groups": 0,
            "n_simulations": n_simulations,
        }

    # Pre-compute: Datum in Float-Tage umrechnen (fuer schnelle Distanzberechnung)
    for g in groups:
        dates_ns = g["dates"].astype("datetime64[D]").astype(np.int64)
        g["days"] = dates_ns  # Tage seit Epoche als int64
        # Schwellenwert pro Record vorberechnen
        g["thresholds"] = np.array(
            [thresholds.get(int(y), 5_382_000) for y in g["years"]],
            dtype=np.float64,
        )

    # Simulationen durchfuehren
    null_counts = np.zeros(n_simulations, dtype=int)

    for sim_i in range(n_simulations):
        sim_total = 0
        for g in groups:
            n = g["n"]
            # Zeitstempel innerhalb der Gruppe permutieren
            perm_idx = rng.permutation(n)
            perm_days = g["days"][perm_idx]
            values = g["values"]
            thresh = g["thresholds"]

            # Greedy-Cluster: Schnelle Version mit numpy
            used = np.zeros(n, dtype=bool)
            for i in range(n):
                if used[i]:
                    continue

                # Zeitliche Naehe berechnen (vektorisiert)
                diffs = np.abs(perm_days - perm_days[i])
                window_mask = (diffs <= window_days) & (~used)
                cluster_size = int(window_mask.sum())

                if cluster_size < 2:
                    continue

                cluster_sum = float(values[window_mask].sum())
                threshold = float(thresh[i])
                prox = abs(cluster_sum - threshold) / threshold * 100

                if prox <= proximity_pct:
                    sim_total += 1

                used |= window_mask

        null_counts[sim_i] = sim_total

    return {
        "null_distribution": null_counts,
        "mean_expected": float(null_counts.mean()),
        "std_expected": float(null_counts.std()),
        "percentiles": {
            "p50": float(np.percentile(null_counts, 50)),
            "p90": float(np.percentile(null_counts, 90)),
            "p95": float(np.percentile(null_counts, 95)),
            "p99": float(np.percentile(null_counts, 99)),
        },
        "n_groups": len(groups),
        "n_simulations": n_simulations,
    }


def compute_splitting_p_value(
    observed_count: int,
    null_result: dict,
) -> dict:
    """Berechnet p-Wert: Ist die beobachtete Anzahl signifikant ueber der Zufallserwartung?

    Args:
        observed_count: Beobachtete Anzahl Splitting-Cluster
        null_result: Ergebnis von simulate_splitting_null_distribution()

    Returns:
        Dict mit observed, expected, ratio, p_value, significant_005, significant_001
    """
    null_dist = null_result["null_distribution"]
    if len(null_dist) == 0:
        return {
            "observed": observed_count,
            "expected": 0.0,
            "ratio": float("inf"),
            "p_value": 1.0,
            "significant_005": False,
            "significant_001": False,
        }

    # Einseitiger p-Wert: Wie oft ist Zufall >= beobachtet?
    p_value = float((null_dist >= observed_count).mean())

    expected = null_result["mean_expected"]
    ratio = observed_count / expected if expected > 0 else float("inf")

    return {
        "observed": observed_count,
        "expected": round(expected, 1),
        "ratio": round(ratio, 2),
        "p_value": round(p_value, 4),
        "significant_005": p_value < 0.05,
        "significant_001": p_value < 0.01,
    }


# --- 2. Multiple-Comparisons-Korrektur ---


def correct_regional_comparisons(
    regional_scores: pd.DataFrame,
    national_mean: float,
    national_std: float,
    total_n: int,
    method: str = "bonferroni",
    alpha: float = 0.05,
) -> pd.DataFrame:
    """Prueft regionale Mean-Scores gegen den nationalen Durchschnitt mit Korrektur.

    Berechnet fuer jede Region einen z-Test gegen den nationalen Mean
    und korrigiert fuer Multiple Comparisons.

    Args:
        regional_scores: DataFrame mit region, count, mean_score (von compute_regional_scores)
        national_mean: Nationaler Mean-Score
        national_std: Nationale Standardabweichung (Einzelrecord-Ebene)
        total_n: Gesamtzahl Records national
        method: "bonferroni" oder "bh" (Benjamini-Hochberg)
        alpha: Signifikanzniveau (vor Korrektur)

    Returns:
        DataFrame mit zusaetzlichen Spalten: z_score, p_value, p_corrected,
        significant, effect_size_d
    """
    result = regional_scores.copy()
    n_comparisons = len(result)

    if n_comparisons == 0:
        result["z_score"] = []
        result["p_value"] = []
        result["p_corrected"] = []
        result["significant"] = []
        result["effect_size_d"] = []
        return result

    # z-Test pro Region: (mean_region - mean_national) / SE
    # SE = std / sqrt(n_region)
    se = national_std / np.sqrt(result["count"])
    z_scores = (result["mean_score"] - national_mean) / se
    p_values = 2 * (1 - stats.norm.cdf(np.abs(z_scores)))  # Zweiseitig

    result["z_score"] = z_scores.round(3)
    result["p_value"] = p_values

    # Korrektur
    if method == "bonferroni":
        result["p_corrected"] = np.minimum(p_values * n_comparisons, 1.0)
    elif method == "bh":
        # Benjamini-Hochberg
        p_arr = np.asarray(p_values, dtype=float)
        sorted_idx = np.argsort(p_arr)
        p_sorted = p_arr[sorted_idx]
        ranks = np.arange(1, n_comparisons + 1)
        p_bh = np.minimum(p_sorted * n_comparisons / ranks, 1.0)
        # Monotonisieren (von hinten nach vorn)
        p_bh_mono = np.minimum.accumulate(p_bh[::-1])[::-1]
        # Zurueck in Original-Reihenfolge
        p_corrected = np.empty(n_comparisons)
        p_corrected[sorted_idx] = p_bh_mono
        result["p_corrected"] = p_corrected
    else:
        raise ValueError(f"Unbekannte Methode: {method}. Erlaubt: 'bonferroni', 'bh'")

    result["p_corrected"] = result["p_corrected"].round(6)
    result["significant"] = result["p_corrected"] < alpha

    # Effektstaerke: Cohen's d
    result["effect_size_d"] = ((result["mean_score"] - national_mean) / national_std).round(3)

    return result.sort_values("p_corrected").reset_index(drop=True)


# --- 3. Zirkularitaets-bereinigter Score ---


INDICATOR_COLUMNS = [
    "ind_1_single_bidder",
    "ind_2_short_deadline",
    "ind_3_procedure_transparency",
    "ind_4_repeat_winner",
    "ind_5_price_anomaly",
    "ind_6_contract_splitting",
    "ind_8_contract_amendments",
]


def compute_score_without_indicator(
    scores: pd.DataFrame,
    exclude_indicator: str,
) -> pd.Series:
    """Berechnet integrity_index OHNE einen bestimmten Indikator.

    Eliminiert Zirkularitaet: Wenn eine Analyse das Merkmal sucht,
    das ein Indikator misst, darf dieser Indikator nicht im Score sein.

    Args:
        scores: DataFrame mit Indikator-Spalten
        exclude_indicator: Name der auszuschliessenden Spalte (z.B. "ind_4_repeat_winner")

    Returns:
        Series mit bereinigtem Score (gleiche Laenge wie scores)
    """
    if exclude_indicator not in INDICATOR_COLUMNS:
        raise ValueError(
            f"Unbekannter Indikator: {exclude_indicator}. "
            f"Erlaubt: {INDICATOR_COLUMNS}"
        )

    remaining = [c for c in INDICATOR_COLUMNS if c != exclude_indicator and c in scores.columns]

    if not remaining:
        return pd.Series(np.nan, index=scores.index)

    return scores[remaining].mean(axis=1)


def find_pairs_without_circularity(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    min_count: int = 3,
    min_score: float = 0.35,
    min_value_eur: float = 0.0,
) -> pd.DataFrame:
    """Findet Buyer-Supplier-Paare mit bereinigtem Score (ohne ind_4_repeat_winner).

    Eliminiert Zirkularitaet: Der Repeat-Winner-Indikator misst genau das,
    was die Paar-Analyse sucht. Score wird ohne ind_4 berechnet.

    Args:
        scores: DataFrame mit ID_NOTICE_CAN + Indikator-Spalten
        meta: DataFrame mit ID_NOTICE_CAN, CAE_NAME, WIN_NAME, VALUE_EURO
        min_count: Mindestanzahl gemeinsamer Vergaben
        min_score: Mindest-Mean-Score (bereinigt, ohne ind_4)
        min_value_eur: Mindestwert fuer VALUE_EURO

    Returns:
        DataFrame mit CAE_NAME, WIN_NAME, count, mean_score_clean,
        mean_score_original, total_value, dropped_by_cleaning
    """
    # Bereinigten Score berechnen
    scores_clean = scores.copy()
    scores_clean["integrity_index_clean"] = compute_score_without_indicator(
        scores, "ind_4_repeat_winner"
    )

    merged = scores_clean[["ID_NOTICE_CAN", "integrity_index", "integrity_index_clean"]].merge(
        meta[["ID_NOTICE_CAN", "CAE_NAME", "WIN_NAME", "VALUE_EURO"]],
        on="ID_NOTICE_CAN",
        how="inner",
    )

    # Platzhalter-Filter
    value_col = merged["VALUE_EURO"].copy()
    if min_value_eur > 0:
        value_col = value_col.where(value_col >= min_value_eur, other=0.0)

    pairs = (
        merged.assign(_value_clean=value_col)
        .groupby(["CAE_NAME", "WIN_NAME"])
        .agg(
            count=("integrity_index_clean", "size"),
            mean_score_clean=("integrity_index_clean", "mean"),
            mean_score_original=("integrity_index", "mean"),
            total_value=("_value_clean", "sum"),
        )
        .reset_index()
    )

    # Filter auf bereinigte Scores
    filtered = pairs[
        (pairs["count"] >= min_count) & (pairs["mean_score_clean"] >= min_score)
    ].copy()

    # Markiere Paare die nur durch Zirkularitaet auffaellig waren
    all_original = pairs[
        (pairs["count"] >= min_count) & (pairs["mean_score_original"] >= min_score)
    ]
    original_keys = set(
        zip(all_original["CAE_NAME"], all_original["WIN_NAME"])
    )
    clean_keys = set(
        zip(filtered["CAE_NAME"], filtered["WIN_NAME"])
    )
    dropped = original_keys - clean_keys

    filtered["dropped_by_cleaning"] = False

    # Info-Spalte: Delta
    filtered["score_delta"] = (
        filtered["mean_score_original"] - filtered["mean_score_clean"]
    ).round(4)

    result = filtered.sort_values("count", ascending=False).reset_index(drop=True)

    return result, len(dropped)
