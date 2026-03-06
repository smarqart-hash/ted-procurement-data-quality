"""Rank-Impact-Analyse: Veraendern Platzhalter das Ranking oder nur die Score-Werte?

Kern-Modul fuer Paper v2. Berechnet Rank-Stabilitaet (Spearman, Kendall),
Dezil-Migration, Indikator-Sensitivitaet, stetige Threshold-Kurve und
Within-Buyer CRI-Vergleich (Fixed Effects).
"""

import numpy as np
import pandas as pd
from scipy import stats

from scripts.analysis.cri_proxy import compute_cri_proxy
from scripts.scoring.compute_scores import (
    INDICATOR_COLUMNS,
    aggregate_to_notice_level,
    compute_all_indicators,
    compute_composite_score,
)
from scripts.scoring.resolve_entities import resolve_scoring_entities


def compute_scores_without_placeholders(
    df_clean: pd.DataFrame,
    df_full: pd.DataFrame,
    threshold: float = 100.0,
    min_value_eur: float = 100.0,
) -> pd.DataFrame:
    """Berechnet Integritaets-Scores OHNE Platzhalter-Records.

    Entfernt Records mit VALUE_EURO < threshold komplett aus dem Datensatz,
    dann durchlaeuft die Standard-Scoring-Pipeline (Aggregation, ER, Indikatoren).

    Args:
        df_clean: Bereinigter TED-Datensatz (Lot-Ebene)
        df_full: Vollstaendiger Datensatz (inkl. Modifications)
        threshold: VALUE_EURO-Schwelle fuer PH-Definition
        min_value_eur: Weitergereicht an compute_all_indicators (Ind 5/6 Filter)

    Returns:
        Score-DataFrame (gleiche Spalten wie integrity_scores.parquet)
    """
    # PH-Records komplett entfernen
    mask = df_clean["VALUE_EURO"].notna() & (df_clean["VALUE_EURO"] >= threshold)
    df_filtered = df_clean[mask].copy().reset_index(drop=True)

    mask_full = df_full["VALUE_EURO"].notna() & (df_full["VALUE_EURO"] >= threshold)
    df_full_filtered = df_full[mask_full].copy().reset_index(drop=True)

    # Standard-Pipeline: Aggregation → ER → Indikatoren → Composite
    df_notices = aggregate_to_notice_level(df_filtered)

    # Entity Resolution
    df_notices = resolve_scoring_entities(df_notices, threshold=85)
    df_full_filtered = resolve_scoring_entities(df_full_filtered, threshold=85)

    # Indikatoren berechnen
    scores = compute_all_indicators(df_notices, df_full_filtered, min_value_eur=min_value_eur)

    # Composite Score
    scores = compute_composite_score(scores)

    return scores


def compare_rank_stability(
    scores_with: pd.DataFrame,
    scores_without: pd.DataFrame,
    top_ns: list[int] | None = None,
) -> dict:
    """Vergleicht Ranking-Stabilitaet zwischen zwei Score-Datensaetzen.

    Inner-Join auf ID_NOTICE_CAN, dann Spearman/Kendall auf integrity_index,
    Dezil-Migration-Matrix und Top-N-Overlap.

    Args:
        scores_with: Scores mit PH-Records (Original)
        scores_without: Scores ohne PH-Records
        top_ns: Liste von N-Werten fuer Top-N-Overlap (Default: [10, 50, 100, 500])

    Returns:
        Dict mit spearman_rho, kendall_tau, top_n_overlap, dezil_migration_matrix,
        n_dezil_changers, pct_dezil_changers, n_matched
    """
    if top_ns is None:
        top_ns = [10, 50, 100, 500]

    # Inner-Join: nur gemeinsame Records
    merged = scores_with[["ID_NOTICE_CAN", "integrity_index"]].merge(
        scores_without[["ID_NOTICE_CAN", "integrity_index"]],
        on="ID_NOTICE_CAN",
        how="inner",
        suffixes=("_with", "_without"),
    )

    n_matched = len(merged)

    if n_matched < 3:
        return {
            "spearman_rho": np.nan,
            "kendall_tau": np.nan,
            "top_n_overlap": {n: np.nan for n in top_ns},
            "dezil_migration_matrix": np.zeros((10, 10), dtype=int),
            "n_dezil_changers": 0,
            "pct_dezil_changers": 0.0,
            "n_matched": n_matched,
        }

    idx_with = merged["integrity_index_with"]
    idx_without = merged["integrity_index_without"]

    # Rank-Korrelationen
    spearman_rho, _ = stats.spearmanr(idx_with, idx_without)
    kendall_tau, _ = stats.kendalltau(idx_with, idx_without)

    # Dezil-Zuordnung (0-9)
    dezil_with = pd.qcut(idx_with, 10, labels=False, duplicates="drop")
    dezil_without = pd.qcut(idx_without, 10, labels=False, duplicates="drop")

    # Migration-Matrix (10x10)
    n_dezils_with = dezil_with.max() + 1 if len(dezil_with) > 0 else 10
    n_dezils_without = dezil_without.max() + 1 if len(dezil_without) > 0 else 10
    n_bins = max(int(n_dezils_with), int(n_dezils_without), 10)

    migration = np.zeros((10, 10), dtype=int)
    for dw, dwo in zip(dezil_with, dezil_without):
        if pd.notna(dw) and pd.notna(dwo):
            row = min(int(dw), 9)
            col = min(int(dwo), 9)
            migration[row, col] += 1

    # Dezil-Wechsler
    valid_mask = dezil_with.notna() & dezil_without.notna()
    n_dezil_changers = int((dezil_with[valid_mask] != dezil_without[valid_mask]).sum())
    pct_dezil_changers = n_dezil_changers / n_matched if n_matched > 0 else 0.0

    # Top-N Overlap (Jaccard)
    top_n_overlap = {}
    for n_val in top_ns:
        if n_val > n_matched:
            top_n_overlap[n_val] = np.nan
            continue
        top_with = set(
            merged.nlargest(n_val, "integrity_index_with")["ID_NOTICE_CAN"]
        )
        top_without = set(
            merged.nlargest(n_val, "integrity_index_without")["ID_NOTICE_CAN"]
        )
        intersection = len(top_with & top_without)
        top_n_overlap[n_val] = intersection / n_val  # Overlap-Anteil

    return {
        "spearman_rho": float(spearman_rho),
        "kendall_tau": float(kendall_tau),
        "top_n_overlap": top_n_overlap,
        "dezil_migration_matrix": migration,
        "n_dezil_changers": n_dezil_changers,
        "pct_dezil_changers": float(pct_dezil_changers),
        "n_matched": n_matched,
    }


def compute_indicator_rank_sensitivity(
    scores_with: pd.DataFrame,
    scores_without: pd.DataFrame,
) -> pd.DataFrame:
    """Pro Indikator: wie stark aendert sich das Ranking?

    Berechnet Spearman-Rho, mittlere absolute Rank-Differenz und
    Top-Dezil-Stabilitaet fuer jeden der 7 Indikatoren.

    Args:
        scores_with: Scores mit PH-Records
        scores_without: Scores ohne PH-Records

    Returns:
        DataFrame(indicator, spearman_rho, mean_abs_rank_delta, pct_top_decile_stable)
    """
    # Inner-Join
    common_ids = set(scores_with["ID_NOTICE_CAN"]) & set(scores_without["ID_NOTICE_CAN"])

    sw = scores_with[scores_with["ID_NOTICE_CAN"].isin(common_ids)].set_index("ID_NOTICE_CAN")
    swo = scores_without[scores_without["ID_NOTICE_CAN"].isin(common_ids)].set_index("ID_NOTICE_CAN")

    # Gleiche Reihenfolge sicherstellen
    swo = swo.reindex(sw.index)

    rows = []
    for col in INDICATOR_COLUMNS:
        if col not in sw.columns or col not in swo.columns:
            continue

        vals_with = sw[col]
        vals_without = swo[col]

        # Nur nicht-NaN Paare
        valid = vals_with.notna() & vals_without.notna()
        vw = vals_with[valid]
        vwo = vals_without[valid]

        if len(vw) < 3:
            rows.append({
                "indicator": col,
                "spearman_rho": np.nan,
                "mean_abs_rank_delta": np.nan,
                "pct_top_decile_stable": np.nan,
            })
            continue

        # Spearman-Rho
        rho, _ = stats.spearmanr(vw, vwo)

        # Rank-Differenzen
        ranks_with = vw.rank(method="average")
        ranks_without = vwo.rank(method="average")
        abs_rank_delta = (ranks_with - ranks_without).abs()
        mean_abs_delta = float(abs_rank_delta.mean())

        # Top-Dezil-Stabilitaet
        top_cutoff_with = vw.quantile(0.9)
        top_cutoff_without = vwo.quantile(0.9)
        top_with = set(vw[vw >= top_cutoff_with].index)
        top_without = set(vwo[vwo >= top_cutoff_without].index)
        if len(top_with) > 0:
            pct_stable = len(top_with & top_without) / len(top_with)
        else:
            pct_stable = np.nan

        rows.append({
            "indicator": col,
            "spearman_rho": float(rho),
            "mean_abs_rank_delta": mean_abs_delta,
            "pct_top_decile_stable": float(pct_stable),
        })

    return pd.DataFrame(rows)


def compute_continuous_threshold_curve(
    df_clean: pd.DataFrame,
    df_full: pd.DataFrame,
    thresholds: list[int] | None = None,
    min_value_eur: float = 100.0,
) -> pd.DataFrame:
    """Stetige Kurve: Rank-Stabilitaet ueber verschiedene PH-Schwellenwerte.

    Fuer jeden Threshold: entferne PH-Records, berechne Scores, vergleiche
    Ranking mit Referenz-Scores (threshold=0, d.h. alle Records).

    ACHTUNG: Mehrere Scoring-Durchlaeufe — Laufzeit proportional zu len(thresholds).

    Args:
        df_clean: Bereinigter TED-Datensatz
        df_full: Vollstaendiger Datensatz
        thresholds: Schwellenwerte in EUR (Default: [1, 5, 10, ..., 200] in 5er-Schritten)
        min_value_eur: Weitergereicht an compute_all_indicators

    Returns:
        DataFrame(threshold, spearman_rho, n_removed, pct_removed)
    """
    if thresholds is None:
        thresholds = list(range(1, 201, 5))

    total = len(df_clean)

    # Referenz-Scores: ALLE Records (threshold=0)
    scores_ref = compute_scores_without_placeholders(
        df_clean, df_full, threshold=0.0, min_value_eur=min_value_eur,
    )

    rows = []
    for i, threshold in enumerate(thresholds):
        # Records unter Threshold zaehlen
        n_removed = int((df_clean["VALUE_EURO"] < threshold).sum())
        pct_removed = n_removed / total if total > 0 else 0.0

        if n_removed == 0:
            # Keine Records entfernt → perfekte Korrelation
            rows.append({
                "threshold": threshold,
                "spearman_rho": 1.0,
                "n_removed": 0,
                "pct_removed": 0.0,
            })
            continue

        # Scores ohne PH berechnen
        scores_filtered = compute_scores_without_placeholders(
            df_clean, df_full, threshold=float(threshold), min_value_eur=min_value_eur,
        )

        # Rank-Stabilitaet (nur Spearman fuer Performance)
        stability = compare_rank_stability(scores_ref, scores_filtered)

        rows.append({
            "threshold": threshold,
            "spearman_rho": stability["spearman_rho"],
            "n_removed": n_removed,
            "pct_removed": pct_removed,
        })

    return pd.DataFrame(rows)


def compute_buyer_fixed_effects_cri(
    df: pd.DataFrame,
    threshold: float = 100.0,
    min_contracts_per_buyer: int = 10,
    min_ph_contracts: int = 3,
    buyer_col: str = "CAE_NAME",
) -> dict:
    """Within-Buyer CRI-Vergleich: PH vs Non-PH Records DESSELBEN Buyers.

    Adressiert Adversarial Finding #2 (CRI-Zirkularitaet): Wenn der CRI-Unterschied
    zwischen PH- und Non-PH-Records nur durch Buyer-Heterogenitaet getrieben ist
    (bestimmte Buyer nutzen Direktvergabe UND melden keine Werte), verschwindet
    der Effekt im Within-Buyer-Design.

    Methode:
    1. CRI fuer ALLE Records berechnen
    2. Pro Buyer: nur Buyer mit >= min_contracts und >= min_ph_contracts PH-Records
    3. Pro Buyer: Delta = mean(CRI_ph) - mean(CRI_non_ph)
    4. Gepaarter t-Test auf mean(Delta) != 0

    Args:
        df: TED-Datensatz
        threshold: PH-Definition (VALUE_EURO < threshold)
        min_contracts_per_buyer: Mindest-Auftraege pro Buyer
        min_ph_contracts: Mindest-PH-Records pro Buyer
        buyer_col: Spalte fuer Buyer-Identifikation

    Returns:
        Dict(mean_delta, median_delta, t_stat, p_value, n_buyers, cohens_d)
    """
    # CRI fuer alle Records berechnen
    cri_df = compute_cri_proxy(df)
    cri_df[buyer_col] = df[buyer_col].values
    cri_df["VALUE_EURO"] = df["VALUE_EURO"].values

    # Nur valide CRI-Werte
    valid = cri_df[cri_df["cri_composite"].notna()].copy()
    valid["is_ph"] = valid["VALUE_EURO"] < threshold

    # Pro Buyer: Filtern nach Mindest-Auftraegen
    buyer_counts = valid.groupby(buyer_col).size()
    buyer_ph_counts = valid[valid["is_ph"]].groupby(buyer_col).size()
    buyer_nonph_counts = valid[~valid["is_ph"]].groupby(buyer_col).size()

    # Buyer die SOWOHL PH- als auch Non-PH-Records haben
    qualified_buyers = set(buyer_counts[buyer_counts >= min_contracts_per_buyer].index)
    qualified_buyers &= set(buyer_ph_counts[buyer_ph_counts >= min_ph_contracts].index)
    qualified_buyers &= set(buyer_nonph_counts.index)  # Muss Non-PH-Records haben

    if len(qualified_buyers) == 0:
        return {
            "mean_delta": np.nan,
            "median_delta": np.nan,
            "t_stat": np.nan,
            "p_value": np.nan,
            "n_buyers": 0,
            "cohens_d": np.nan,
        }

    # Within-Buyer Deltas berechnen
    deltas = []
    for buyer in qualified_buyers:
        buyer_data = valid[valid[buyer_col] == buyer]
        mean_ph = buyer_data.loc[buyer_data["is_ph"], "cri_composite"].mean()
        mean_non_ph = buyer_data.loc[~buyer_data["is_ph"], "cri_composite"].mean()
        deltas.append(mean_ph - mean_non_ph)

    deltas = np.array(deltas)
    n_buyers = len(deltas)

    if n_buyers < 2:
        return {
            "mean_delta": float(deltas[0]) if n_buyers == 1 else np.nan,
            "median_delta": float(deltas[0]) if n_buyers == 1 else np.nan,
            "t_stat": np.nan,
            "p_value": np.nan,
            "n_buyers": n_buyers,
            "cohens_d": np.nan,
        }

    # Gepaarter t-Test: H0: mean(delta) = 0
    t_stat, p_value = stats.ttest_1samp(deltas, 0.0)

    # Cohen's d fuer gepaarten Test
    cohens_d = float(deltas.mean() / deltas.std(ddof=1)) if deltas.std(ddof=1) > 0 else 0.0

    return {
        "mean_delta": float(deltas.mean()),
        "median_delta": float(np.median(deltas)),
        "t_stat": float(t_stat),
        "p_value": float(p_value),
        "n_buyers": n_buyers,
        "cohens_d": cohens_d,
    }


def compute_random_removal_benchmark(
    scores_with: pd.DataFrame,
    scores_without: pd.DataFrame,
    n_iterations: int = 50,
    seed: int = 42,
) -> dict:
    """Kontrollexperiment: Rank-Stabilitaet bei ZUFAELLIGEM Record-Removal.

    Entfernt dieselbe Anzahl Records wie im PH-Counterfactual, aber zufaellig
    statt gezielt. Vergleicht Spearman rho und ind_4-Stabilitaet gegen das
    tatsaechliche PH-Removal — wenn Random-Removal aehnliche Instabilitaet
    zeigt, ist ind_4 generell fragil bei Sample-Aenderungen, nicht
    PH-spezifisch.

    Args:
        scores_with: Scores mit PH-Records (Original, voller Datensatz)
        scores_without: Scores ohne PH-Records (Counterfactual)
        n_iterations: Anzahl Zufalls-Durchlaeufe
        seed: Seed fuer Reproduzierbarkeit

    Returns:
        Dict mit:
        - n_removed: Anzahl entfernter Records pro Iteration
        - composite_rho_ph: Spearman rho des tatsaechlichen PH-Removals
        - composite_rho_random_mean: Mittelwert rho ueber Zufalls-Iterationen
        - composite_rho_random_std: StdDev der Zufalls-rhos
        - ind4_rho_ph: ind_4-Spearman rho des PH-Removals
        - ind4_rho_random_mean: Mittelwert ind_4-rho ueber Zufalls-Iterationen
        - ind4_rho_random_std: StdDev der ind_4-rhos
        - composite_rhos: Liste aller Zufalls-rhos
        - ind4_rhos: Liste aller Zufalls-ind_4-rhos
        - n_iterations: Anzahl Durchlaeufe
    """
    rng = np.random.default_rng(seed)

    # Wie viele Records wurden beim PH-Removal entfernt?
    common_ids = set(scores_with["ID_NOTICE_CAN"]) & set(scores_without["ID_NOTICE_CAN"])
    removed_ids = set(scores_with["ID_NOTICE_CAN"]) - common_ids
    n_removed = len(removed_ids)

    # PH-Removal Metriken (Referenz)
    stability_ph = compare_rank_stability(scores_with, scores_without)
    composite_rho_ph = stability_ph["spearman_rho"]

    # ind_4-Rho des PH-Removals
    ind4_sensitivity_ph = compute_indicator_rank_sensitivity(scores_with, scores_without)
    ind4_row = ind4_sensitivity_ph[ind4_sensitivity_ph["indicator"] == "ind_4_repeat_winner"]
    ind4_rho_ph = float(ind4_row["spearman_rho"].iloc[0]) if len(ind4_row) > 0 else np.nan

    # Random-Removal: N Records zufaellig entfernen (aus scores_with)
    all_ids = list(scores_with["ID_NOTICE_CAN"])
    composite_rhos = []
    ind4_rhos = []

    for i in range(n_iterations):
        # Zufaellige IDs zum Entfernen waehlen
        remove_idx = rng.choice(len(all_ids), size=n_removed, replace=False)
        remove_set = {all_ids[j] for j in remove_idx}
        keep_mask = ~scores_with["ID_NOTICE_CAN"].isin(remove_set)
        scores_random = scores_with[keep_mask].copy()

        # Composite rho
        stab = compare_rank_stability(scores_with, scores_random)
        composite_rhos.append(stab["spearman_rho"])

        # ind_4 rho
        ind4_sens = compute_indicator_rank_sensitivity(scores_with, scores_random)
        ind4_r = ind4_sens[ind4_sens["indicator"] == "ind_4_repeat_winner"]
        if len(ind4_r) > 0:
            ind4_rhos.append(float(ind4_r["spearman_rho"].iloc[0]))
        else:
            ind4_rhos.append(np.nan)

    return {
        "n_removed": n_removed,
        "composite_rho_ph": float(composite_rho_ph),
        "composite_rho_random_mean": float(np.nanmean(composite_rhos)),
        "composite_rho_random_std": float(np.nanstd(composite_rhos)),
        "ind4_rho_ph": float(ind4_rho_ph),
        "ind4_rho_random_mean": float(np.nanmean(ind4_rhos)),
        "ind4_rho_random_std": float(np.nanstd(ind4_rhos)),
        "composite_rhos": [float(r) for r in composite_rhos],
        "ind4_rhos": [float(r) for r in ind4_rhos],
        "n_iterations": n_iterations,
    }
