"""Lead-Investigation: Stufe-2a-Analysen fuer alle 6 Leads.

Arbeitet mit integrity_scores.parquet + clean.parquet.
Keine externen APIs — nur lokale Daten.
"""
import numpy as np
import pandas as pd

from scripts.analysis.cluster_investigation import IND_COLS, IND_LABELS
from scripts.enrichment.ted_fulltext import check_framework_agreement, fetch_notices_batch


STADTSTAATEN = {"DE3": "Berlin", "DE5": "Bremen", "DE6": "Hamburg"}


def decompose_price_by_cpv(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    nuts2_filter: str = "DE5",
    min_count: int = 5,
) -> pd.DataFrame:
    """Zerlegt Preisanomalie-Score nach CPV-Division: Region vs. Bund.

    Beantwortet: Ist der Preiseffekt breit oder auf 1-2 CPVs konzentriert?

    Args:
        scores: DataFrame mit ID_NOTICE_CAN, ind_5_price_anomaly
        meta: DataFrame mit ID_NOTICE_CAN, TAL_LOCATION_NUTS, CPV, VALUE_EURO
        nuts2_filter: NUTS2-Praefix der Zielregion (z.B. "DE5" fuer Bremen)
        min_count: Mindestanzahl pro CPV-Division in der Region

    Returns:
        DataFrame mit cpv_div, count_region, count_bund,
        mean_price_anomaly_region, mean_price_anomaly_bund, delta_price_anomaly,
        mean_value_region, mean_value_bund — sortiert nach delta absteigend
    """
    merged = scores[["ID_NOTICE_CAN", "ind_5_price_anomaly"]].merge(
        meta[["ID_NOTICE_CAN", "TAL_LOCATION_NUTS", "CPV", "VALUE_EURO"]],
        on="ID_NOTICE_CAN",
        how="inner",
    )
    merged["nuts2"] = merged["TAL_LOCATION_NUTS"].astype(str).str[:3]
    merged["cpv_div"] = merged["CPV"].astype(str).str[:5]
    merged = merged.dropna(subset=["ind_5_price_anomaly"])

    region = merged[merged["nuts2"] == nuts2_filter]
    if region.empty:
        return pd.DataFrame()

    # Pro CPV-Division: Region vs. Bund
    region_agg = (
        region.groupby("cpv_div")
        .agg(
            count_region=("ind_5_price_anomaly", "size"),
            mean_price_anomaly_region=("ind_5_price_anomaly", "mean"),
            mean_value_region=("VALUE_EURO", "mean"),
        )
        .reset_index()
    )
    bund_agg = (
        merged.groupby("cpv_div")
        .agg(
            count_bund=("ind_5_price_anomaly", "size"),
            mean_price_anomaly_bund=("ind_5_price_anomaly", "mean"),
            mean_value_bund=("VALUE_EURO", "mean"),
        )
        .reset_index()
    )

    result = region_agg.merge(bund_agg, on="cpv_div", how="left")
    result = result[result["count_region"] >= min_count]
    result["delta_price_anomaly"] = (
        result["mean_price_anomaly_region"] - result["mean_price_anomaly_bund"]
    )
    return result.sort_values("delta_price_anomaly", ascending=False).reset_index(
        drop=True
    )


def benchmark_stadtstaaten(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    min_count: int = 10,
) -> pd.DataFrame:
    """Vergleicht die 3 Stadtstaaten (Bremen, Berlin, Hamburg) + Bund-Referenz.

    Pro Stadtstaat: Mean-Score, Mean pro Indikator, Verfahrensart-Mix.

    Args:
        scores: DataFrame mit ID_NOTICE_CAN, integrity_index, ind_*-Spalten
        meta: DataFrame mit ID_NOTICE_CAN, TAL_LOCATION_NUTS, TOP_TYPE
        min_count: Mindestanzahl pro Stadtstaat

    Returns:
        DataFrame mit nuts2, name, count, mean_score, mean_{ind},
        ope_share, bund_mean_score — sortiert nach mean_score absteigend
    """
    score_cols = ["ID_NOTICE_CAN", "integrity_index"] + [
        c for c in IND_COLS if c in scores.columns
    ]
    merged = scores[score_cols].merge(
        meta[["ID_NOTICE_CAN", "TAL_LOCATION_NUTS", "TOP_TYPE"]],
        on="ID_NOTICE_CAN",
        how="inner",
    )
    merged["nuts2"] = merged["TAL_LOCATION_NUTS"].astype(str).str[:3]

    bund_mean = float(merged["integrity_index"].mean())

    rows = []
    for nuts2, name in STADTSTAATEN.items():
        region = merged[merged["nuts2"] == nuts2]
        if len(region) < min_count:
            continue

        row = {
            "nuts2": nuts2,
            "name": name,
            "count": len(region),
            "mean_score": float(region["integrity_index"].mean()),
            "bund_mean_score": bund_mean,
        }

        # Mean pro Indikator
        for col in IND_COLS:
            if col in region.columns:
                label = IND_LABELS.get(col, col)
                row[f"mean_{label}"] = float(region[col].mean())

        # OPE-Anteil
        if "TOP_TYPE" in region.columns:
            row["ope_share"] = float((region["TOP_TYPE"] == "OPE").mean())

        rows.append(row)

    result = pd.DataFrame(rows)
    if result.empty:
        return result
    return result.sort_values("mean_score", ascending=False).reset_index(drop=True)


def decompose_city_scores(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    city: str = "Frankfurt am Main",
    top_n_buyers: int = 10,
) -> dict:
    """Zerlegt Score einer Stadt in Indikator-Beitraege + Top-Buyer.

    Args:
        scores: DataFrame mit ID_NOTICE_CAN, integrity_index, ind_*-Spalten
        meta: DataFrame mit ID_NOTICE_CAN, CAE_TOWN, CAE_NAME, TOP_TYPE
        city: Stadtname (exakter Match auf CAE_TOWN)
        top_n_buyers: Anzahl Top-Buyer nach Mean-Score

    Returns:
        dict mit: city, count, mean_score, bund_mean_score,
        indicator_means (dict), dominant_indicator, top_buyers (list of dicts)
    """
    score_cols = ["ID_NOTICE_CAN", "integrity_index"] + [
        c for c in IND_COLS if c in scores.columns
    ]
    merged = scores[score_cols].merge(
        meta[["ID_NOTICE_CAN", "CAE_TOWN", "CAE_NAME", "TOP_TYPE"]],
        on="ID_NOTICE_CAN",
        how="inner",
    )

    city_data = merged[merged["CAE_TOWN"] == city]
    if city_data.empty:
        return {
            "city": city,
            "count": 0,
            "mean_score": np.nan,
            "bund_mean_score": np.nan,
            "indicator_means": {},
            "dominant_indicator": "keine",
            "top_buyers": [],
        }

    bund_mean = float(merged["integrity_index"].mean())

    # Indikator-Means
    indicator_means = {}
    dominant_val = 0.0
    dominant_name = "keine"
    for col in IND_COLS:
        if col in city_data.columns:
            label = IND_LABELS.get(col, col)
            mean_val = float(city_data[col].mean())
            indicator_means[label] = mean_val
            if mean_val > dominant_val:
                dominant_val = mean_val
                dominant_name = label

    # Top-Buyer
    buyer_agg = (
        city_data.groupby("CAE_NAME")
        .agg(count=("integrity_index", "size"), mean_score=("integrity_index", "mean"))
        .reset_index()
        .sort_values("mean_score", ascending=False)
        .head(top_n_buyers)
    )
    top_buyers = buyer_agg.to_dict("records")

    return {
        "city": city,
        "count": len(city_data),
        "mean_score": float(city_data["integrity_index"].mean()),
        "bund_mean_score": bund_mean,
        "indicator_means": indicator_means,
        "dominant_indicator": dominant_name,
        "top_buyers": top_buyers,
    }


def filter_investigative_shifts(
    shifts: pd.DataFrame,
    top_n: int = 20,
    min_delta: float = 0.05,
) -> pd.DataFrame:
    """Filtert Temporal-Shifts auf investigativ relevante Faelle.

    Nur: positive Deltas (Score-Verschlechterung) + Non-COVID.

    Args:
        shifts: Output von deepdive.detect_buyer_score_shifts()
        top_n: Maximale Anzahl Ergebnisse
        min_delta: Mindest-Score-Anstieg

    Returns:
        Gefilterte Shifts, sortiert nach delta absteigend
    """
    filtered = shifts[
        (~shifts["is_covid_shift"]) & (shifts["delta"] > min_delta)
    ].copy()
    return (
        filtered.sort_values("delta", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )


def sample_ope_for_review(
    ope_validated: pd.DataFrame,
    n: int = 20,
    seed: int = 42,
) -> pd.DataFrame:
    """Zieht Zufallsstichprobe aus OPE-Anomalien fuer manuelle Pruefung.

    Schliesst likely_artifacts aus. Generiert TED-Links.

    Args:
        ope_validated: Output von deepdive.validate_ope_top_n() —
                       muss 'classification' und 'ID_NOTICE_CAN' enthalten
        n: Stichprobengroesse
        seed: Random-Seed fuer Reproduzierbarkeit

    Returns:
        DataFrame mit Stichprobe + ted_url Spalte
    """
    candidates = ope_validated[
        ope_validated["classification"] != "likely_artifact"
    ].copy()

    sample_size = min(n, len(candidates))
    if sample_size == 0:
        result = candidates.head(0).copy()
        result["ted_url"] = pd.Series(dtype=str)
        return result

    sampled = candidates.sample(n=sample_size, random_state=seed).copy()
    sampled["ted_url"] = sampled["ID_NOTICE_CAN"].apply(
        lambda x: f"https://ted.europa.eu/en/notice/-/detail/{x}"
    )
    return sampled.reset_index(drop=True)


def find_cross_lead_buyers(
    splitting_clusters: pd.DataFrame,
    suspicious_pairs: pd.DataFrame,
    temporal_shifts: pd.DataFrame,
) -> pd.DataFrame:
    """Findet Buyer die in mehreren Leads erscheinen.

    Buyer mit >= 2 Lead-Treffern haben die hoechste investigative Prioritaet.

    Args:
        splitting_clusters: Output von find_splitting_clusters() — CAE_NAME
        suspicious_pairs: Output von find_suspicious_pairs() — CAE_NAME
        temporal_shifts: Output von detect_buyer_score_shifts() — CAE_NAME

    Returns:
        DataFrame mit CAE_NAME, n_leads, in_splitting, in_pairs, in_shifts,
        sortiert nach n_leads absteigend
    """
    splitting_buyers = (
        set(splitting_clusters["CAE_NAME"].unique())
        if not splitting_clusters.empty
        else set()
    )
    pairs_buyers = (
        set(suspicious_pairs["CAE_NAME"].unique())
        if not suspicious_pairs.empty
        else set()
    )
    shifts_buyers = (
        set(temporal_shifts["CAE_NAME"].unique())
        if not temporal_shifts.empty
        else set()
    )

    all_buyers = splitting_buyers | pairs_buyers | shifts_buyers

    rows = []
    for buyer in all_buyers:
        in_splitting = buyer in splitting_buyers
        in_pairs = buyer in pairs_buyers
        in_shifts = buyer in shifts_buyers
        n_leads = sum([in_splitting, in_pairs, in_shifts])
        rows.append(
            {
                "CAE_NAME": buyer,
                "n_leads": n_leads,
                "in_splitting": in_splitting,
                "in_pairs": in_pairs,
                "in_shifts": in_shifts,
            }
        )

    result = pd.DataFrame(rows)
    if result.empty:
        return result
    return result.sort_values("n_leads", ascending=False).reset_index(drop=True)


def check_pairs_for_frameworks(
    pairs: pd.DataFrame,
    meta: pd.DataFrame,
    max_notices_per_pair: int = 5,
) -> pd.DataFrame:
    """Prueft Top-Buyer-Supplier-Paare auf Rahmenvertraege via TED API.

    Fuer jedes Paar werden bis zu max_notices_per_pair Notices abgerufen
    und auf Rahmenvertrags-Signalwoerter geprueft.

    Args:
        pairs: Output von find_suspicious_pairs() — CAE_NAME, WIN_NAME, count, ...
        meta: DataFrame mit ID_NOTICE_CAN, CAE_NAME, WIN_NAME
        max_notices_per_pair: Max. Notices pro Paar zum Pruefen

    Returns:
        pairs mit zusaetzlichen Spalten: framework_rate, n_checked, notice_ids_checked
    """
    result = pairs.copy()
    framework_rates = []
    n_checked_list = []
    ids_checked_list = []

    for _, row in pairs.iterrows():
        buyer, supplier = row["CAE_NAME"], row["WIN_NAME"]
        # Notice-IDs fuer dieses Paar finden
        pair_notices = meta[
            (meta["CAE_NAME"] == buyer) & (meta["WIN_NAME"] == supplier)
        ]["ID_NOTICE_CAN"].tolist()

        sample_ids = pair_notices[:max_notices_per_pair]
        if not sample_ids:
            framework_rates.append(np.nan)
            n_checked_list.append(0)
            ids_checked_list.append([])
            continue

        notices = fetch_notices_batch(sample_ids)
        n_checked = len(notices)
        n_framework = sum(
            check_framework_agreement(notice) for notice in notices.values()
        )

        framework_rates.append(n_framework / n_checked if n_checked > 0 else np.nan)
        n_checked_list.append(n_checked)
        ids_checked_list.append(list(notices.keys()))

    result["framework_rate"] = framework_rates
    result["n_checked"] = n_checked_list
    result["notice_ids_checked"] = ids_checked_list
    return result
