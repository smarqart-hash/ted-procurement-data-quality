"""Cluster-Investigation: Funktionen zur Einkreisung auffaelliger Vergabe-Cluster.

Stufe 1 (Desk Research): Arbeitet nur mit vorhandenen Daten,
keine externen APIs oder Datenbanken.
"""
import numpy as np
import pandas as pd


# Indikator-Spalten (v1.1, 7 Stueck)
IND_COLS = [
    "ind_1_single_bidder",
    "ind_2_short_deadline",
    "ind_3_procedure_transparency",
    "ind_4_repeat_winner",
    "ind_5_price_anomaly",
    "ind_6_contract_splitting",
    "ind_8_contract_amendments",
]

# Kurzbezeichnungen fuer Ausgabe
IND_LABELS = {
    "ind_1_single_bidder": "single_bidder",
    "ind_2_short_deadline": "short_deadline",
    "ind_3_procedure_transparency": "procedure_transparency",
    "ind_4_repeat_winner": "repeat_winner",
    "ind_5_price_anomaly": "price_anomaly",
    "ind_6_contract_splitting": "contract_splitting",
    "ind_8_contract_amendments": "contract_amendments",
}


def _identify_driver(row: pd.Series) -> str:
    """Bestimmt den staerksten Indikator fuer einen Record."""
    ind_vals = {IND_LABELS[c]: row.get(c, np.nan) for c in IND_COLS if c in row.index}
    valid = {k: v for k, v in ind_vals.items() if pd.notna(v)}
    if not valid:
        return "keine"
    return max(valid, key=valid.get)


def find_ope_anomalies(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    percentile: float = 0.95,
) -> pd.DataFrame:
    """Identifiziert OPE-Vergaben mit hohem Integrity Score.

    Offene Verfahren sollten normalerweise niedrige Scores haben.
    Faelle die trotzdem hoch scoren sind investigativ besonders interessant.

    Args:
        scores: DataFrame mit ID_NOTICE_CAN, integrity_index, ind_*-Spalten
        meta: DataFrame mit ID_NOTICE_CAN, TOP_TYPE, CAE_NAME, WIN_NAME, VALUE_EURO
        percentile: Score-Schwelle (Quantil, 0.0-1.0)

    Returns:
        DataFrame mit OPE-Anomalien, absteigend nach Score, inkl. 'driver'-Spalte
    """
    threshold = scores["integrity_index"].quantile(percentile)
    high_scores = scores[scores["integrity_index"] >= threshold]

    merged = high_scores.merge(meta, on="ID_NOTICE_CAN", how="left")
    ope_only = merged[merged["TOP_TYPE"] == "OPE"].copy()

    if ope_only.empty:
        return ope_only

    ope_only["driver"] = ope_only.apply(_identify_driver, axis=1)
    return ope_only.sort_values("integrity_index", ascending=False).reset_index(drop=True)


def find_suspicious_pairs(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    min_count: int = 3,
    min_score: float = 0.35,
    min_value_eur: float = 0.0,
) -> pd.DataFrame:
    """Findet Buyer-Supplier-Paare mit hoher Wiederholung und hohem Score.

    Args:
        scores: DataFrame mit ID_NOTICE_CAN, integrity_index
        meta: DataFrame mit ID_NOTICE_CAN, CAE_NAME, WIN_NAME, VALUE_EURO
        min_count: Mindestanzahl gemeinsamer Vergaben
        min_score: Mindest-Mean-Score des Paares
        min_value_eur: Mindestwert fuer VALUE_EURO bei Volumen-Aggregation

    Returns:
        DataFrame mit CAE_NAME, WIN_NAME, count, mean_score, total_value
    """
    merged = scores[["ID_NOTICE_CAN", "integrity_index"]].merge(
        meta[["ID_NOTICE_CAN", "CAE_NAME", "WIN_NAME", "VALUE_EURO"]],
        on="ID_NOTICE_CAN",
        how="inner",
    )

    # Platzhalter-Filter fuer Volumen-Aggregation
    value_col = merged["VALUE_EURO"].copy()
    if min_value_eur > 0:
        value_col = value_col.where(value_col >= min_value_eur, other=0.0)

    pairs = (
        merged.assign(_value_clean=value_col)
        .groupby(["CAE_NAME", "WIN_NAME"])
        .agg(
            count=("integrity_index", "size"),
            mean_score=("integrity_index", "mean"),
            total_value=("_value_clean", "sum"),
        )
        .reset_index()
    )

    filtered = pairs[
        (pairs["count"] >= min_count) & (pairs["mean_score"] >= min_score)
    ]

    return filtered.sort_values("count", ascending=False).reset_index(drop=True)


# EU-Schwellenwerte Bau pro Periode (identisch mit indicators.py)
_THRESHOLDS = {
    2018: 5_548_000, 2019: 5_548_000,
    2020: 5_350_000, 2021: 5_350_000,
    2022: 5_382_000, 2023: 5_382_000,
}


def find_splitting_clusters(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    min_splitting_score: float = 0.3,
    window_days: int = 60,
) -> pd.DataFrame:
    """Vertieft Splitting-Kandidaten: zeigt Cluster mit Einzelvergaben.

    Findet Gruppen gleicher Buyer + CPV innerhalb eines Zeitfensters,
    deren Summe nahe am EU-Schwellenwert liegt.

    Args:
        scores: DataFrame mit ID_NOTICE_CAN, ind_6_contract_splitting
        meta: DataFrame mit ID_NOTICE_CAN, CAE_NAME, CPV, VALUE_EURO, DT_DISPATCH, YEAR
        min_splitting_score: Mindest-Splitting-Score fuer Aufnahme
        window_days: Zeitfenster in Tagen

    Returns:
        DataFrame mit Cluster-Details (buyer, cpv, cluster_sum, cluster_size,
        threshold, threshold_proximity_pct, notice_ids)
    """
    merged = scores[["ID_NOTICE_CAN", "ind_6_contract_splitting"]].merge(
        meta[["ID_NOTICE_CAN", "CAE_NAME", "CPV", "VALUE_EURO", "DT_DISPATCH", "YEAR"]],
        on="ID_NOTICE_CAN",
        how="inner",
    )

    candidates = merged[merged["ind_6_contract_splitting"] >= min_splitting_score].copy()

    if candidates.empty:
        return pd.DataFrame(columns=[
            "CAE_NAME", "cpv_div", "cluster_sum", "cluster_size",
            "threshold", "threshold_proximity_pct", "notice_ids",
        ])

    candidates["dt_parsed"] = pd.to_datetime(
        candidates["DT_DISPATCH"], format="%d/%m/%y", errors="coerce"
    )
    candidates["cpv_div"] = candidates["CPV"].astype(str).str[:5]
    candidates = candidates.sort_values("dt_parsed")

    clusters = []
    seen_ids = set()

    for (buyer, cpv_div), group in candidates.groupby(["CAE_NAME", "cpv_div"]):
        if len(group) < 2:
            continue

        dates = group["dt_parsed"].values
        values = group["VALUE_EURO"].values
        ids = group["ID_NOTICE_CAN"].values
        years = group["YEAR"].values

        for i in range(len(group)):
            if ids[i] in seen_ids:
                continue
            dt_i = dates[i]
            if pd.isna(dt_i):
                continue
            window = (
                abs((dates - dt_i).astype("timedelta64[D]").astype(float)) <= window_days
            )
            cluster_ids = ids[window]
            cluster_sum = float(values[window].sum())
            cluster_size = int(window.sum())

            if cluster_size < 2:
                continue

            year_i = int(years[i])
            threshold = _THRESHOLDS.get(year_i, 5_382_000)
            proximity_pct = abs(cluster_sum - threshold) / threshold * 100

            clusters.append({
                "CAE_NAME": buyer,
                "cpv_div": cpv_div,
                "cluster_sum": cluster_sum,
                "cluster_size": cluster_size,
                "threshold": threshold,
                "threshold_proximity_pct": round(proximity_pct, 1),
                "notice_ids": list(cluster_ids),
            })
            for cid in cluster_ids:
                seen_ids.add(cid)

    if not clusters:
        return pd.DataFrame(columns=[
            "CAE_NAME", "cpv_div", "cluster_sum", "cluster_size",
            "threshold", "threshold_proximity_pct", "notice_ids",
        ])

    return (
        pd.DataFrame(clusters)
        .sort_values("threshold_proximity_pct")
        .reset_index(drop=True)
    )


# NUTS-2 Bundesland-Mapping (3-stellig → Bundesland)
NUTS2_LABELS = {
    "DE1": "Baden-Wuerttemberg",
    "DE2": "Bayern",
    "DE3": "Berlin",
    "DE4": "Brandenburg",
    "DE5": "Bremen",
    "DE6": "Hamburg",
    "DE7": "Hessen",
    "DE8": "Mecklenburg-Vorpommern",
    "DE9": "Niedersachsen",
    "DEA": "Nordrhein-Westfalen",
    "DEB": "Rheinland-Pfalz",
    "DEC": "Saarland",
    "DED": "Sachsen",
    "DEE": "Sachsen-Anhalt",
    "DEF": "Schleswig-Holstein",
    "DEG": "Thueringen",
}


def compute_regional_scores(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    level: str = "nuts2",
    min_count: int = 10,
) -> pd.DataFrame:
    """Aggregiert Integrity Scores nach Region.

    Args:
        scores: DataFrame mit ID_NOTICE_CAN, integrity_index
        meta: DataFrame mit ID_NOTICE_CAN, TAL_LOCATION_NUTS, CAE_TOWN
        level: "nuts2" (Bundesland, 3 Zeichen) oder "town" (CAE_TOWN)
        min_count: Mindestanzahl Vergaben pro Region

    Returns:
        DataFrame mit region, count, mean_score, std_score, p90_score
    """
    merged = scores[["ID_NOTICE_CAN", "integrity_index"]].merge(
        meta[["ID_NOTICE_CAN", "TAL_LOCATION_NUTS", "CAE_TOWN"]],
        on="ID_NOTICE_CAN",
        how="inner",
    )

    if level == "nuts2":
        merged["region"] = merged["TAL_LOCATION_NUTS"].astype(str).str[:3]
    elif level == "town":
        merged["region"] = merged["CAE_TOWN"]
    else:
        raise ValueError(f"Unbekanntes Level: {level}. Erlaubt: 'nuts2', 'town'")

    grouped = (
        merged.groupby("region")["integrity_index"]
        .agg(
            count="count",
            mean_score="mean",
            std_score="std",
            p90_score=lambda x: x.quantile(0.9),
        )
        .reset_index()
    )

    filtered = grouped[grouped["count"] >= min_count]

    return filtered.sort_values("mean_score", ascending=False).reset_index(drop=True)


# --- Flanke 5: PH-Exposure fuer Buyer-Supplier-Paare ---


def check_pairs_placeholder_exposure(
    pairs: pd.DataFrame,
    meta: pd.DataFrame,
    threshold: float = 100.0,
) -> dict:
    """Prueft ob Buyer-Supplier-Paare ueberproportional Platzhalter-Auftraege enthalten.

    Args:
        pairs: DataFrame mit CAE_NAME, WIN_NAME (aus find_suspicious_pairs)
        meta: DataFrame mit CAE_NAME, WIN_NAME, VALUE_EURO
        threshold: Platzhalter-Schwelle

    Returns:
        Dict mit Exposure-Statistiken und Fisher's exact test
    """
    from scipy.stats import fisher_exact

    if len(pairs) == 0:
        return {
            "total_pairs": 0,
            "pairs_with_any_ph": 0,
            "pairs_ph_rate": 0.0,
            "notices_in_pairs": 0,
            "ph_notices_in_pairs": 0,
            "ph_rate_in_pairs": 0.0,
            "ph_rate_baseline": 0.0,
            "fishers_p": 1.0,
        }

    # Baseline: PH-Rate im Gesamtdatensatz
    meta_with_value = meta[meta["VALUE_EURO"].notna()]
    total_ph = (meta_with_value["VALUE_EURO"] < threshold).sum()
    total_non_ph = len(meta_with_value) - total_ph
    ph_rate_baseline = total_ph / len(meta_with_value) if len(meta_with_value) > 0 else 0.0

    # Pro Paar: Notices finden und PH-Status pruefen
    pairs_with_ph = 0
    all_pair_notices_ph = 0
    all_pair_notices_total = 0

    for _, pair_row in pairs.iterrows():
        mask = (
            (meta["CAE_NAME"] == pair_row["CAE_NAME"])
            & (meta["WIN_NAME"] == pair_row["WIN_NAME"])
            & meta["VALUE_EURO"].notna()
        )
        pair_notices = meta.loc[mask, "VALUE_EURO"]
        n_ph = (pair_notices < threshold).sum()

        all_pair_notices_total += len(pair_notices)
        all_pair_notices_ph += n_ph

        if n_ph > 0:
            pairs_with_ph += 1

    # Fisher's exact test: PH-Rate in Paaren vs. Baseline
    # Contingency: [[PH_in_pairs, nonPH_in_pairs], [PH_rest, nonPH_rest]]
    ph_rest = total_ph - all_pair_notices_ph
    non_ph_in_pairs = all_pair_notices_total - all_pair_notices_ph
    non_ph_rest = total_non_ph - non_ph_in_pairs

    # Sicherstellen dass keine negativen Werte entstehen
    ph_rest = max(0, ph_rest)
    non_ph_rest = max(0, non_ph_rest)

    table = np.array([
        [all_pair_notices_ph, non_ph_in_pairs],
        [ph_rest, non_ph_rest],
    ])

    if table.sum() > 0 and all_pair_notices_total > 0:
        _, p_val = fisher_exact(table, alternative="two-sided")
    else:
        p_val = 1.0

    ph_rate_pairs = (
        all_pair_notices_ph / all_pair_notices_total
        if all_pair_notices_total > 0
        else 0.0
    )

    return {
        "total_pairs": len(pairs),
        "pairs_with_any_ph": pairs_with_ph,
        "pairs_ph_rate": pairs_with_ph / len(pairs) if len(pairs) > 0 else 0.0,
        "notices_in_pairs": all_pair_notices_total,
        "ph_notices_in_pairs": all_pair_notices_ph,
        "ph_rate_in_pairs": ph_rate_pairs,
        "ph_rate_baseline": ph_rate_baseline,
        "fishers_p": float(p_val),
    }
