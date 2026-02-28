"""Full Sweep: Confounder-Bereinigung, neue Hypothesen, Interaktionsterme.

Phase 1: Confounder (H1, H3, H6)
Phase 2: Neue Hypothesen (H2, H4, H5, H7, H8, H9)
Phase 3: Cross-Indikator-Interaktionen
Phase 4: H2 Vertiefung (Interaktion, Temporal, Matched)
"""
import itertools

import numpy as np
import pandas as pd
from scipy import stats

from scripts.analysis.cluster_investigation import IND_COLS


def analyze_framework_impact(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
) -> pd.DataFrame:
    """H6: Vergleicht Scores zwischen Rahmenvereinbarungen und Einzelvergaben.

    Berechnet Mann-Whitney-U-Test fuer ind_4_repeat_winner und integrity_index.
    """
    merged = scores.merge(
        meta[["ID_NOTICE_CAN", "B_FRA_AGREEMENT"]], on="ID_NOTICE_CAN"
    )
    merged["is_framework"] = merged["B_FRA_AGREEMENT"].str.upper() == "Y"

    groups = []
    for is_fw, grp in merged.groupby("is_framework"):
        row = {
            "is_framework": is_fw,
            "group": "Rahmenvereinbarung" if is_fw else "Einzelvergabe",
            "count": len(grp),
            "mean_ind4": grp["ind_4_repeat_winner"].mean(),
            "mean_integrity": grp["integrity_index"].mean(),
        }
        groups.append(row)

    result = pd.DataFrame(groups)

    # Mann-Whitney U-Test fuer ind_4
    fw_scores = merged.loc[merged["is_framework"], "ind_4_repeat_winner"].dropna()
    no_fw_scores = merged.loc[~merged["is_framework"], "ind_4_repeat_winner"].dropna()
    if len(fw_scores) > 0 and len(no_fw_scores) > 0:
        _, p_val = stats.mannwhitneyu(
            fw_scores, no_fw_scores, alternative="two-sided"
        )
        result["p_value_ind4"] = p_val
    else:
        result["p_value_ind4"] = np.nan

    # Mann-Whitney U-Test fuer integrity_index
    fw_int = merged.loc[merged["is_framework"], "integrity_index"].dropna()
    no_fw_int = merged.loc[~merged["is_framework"], "integrity_index"].dropna()
    if len(fw_int) > 0 and len(no_fw_int) > 0:
        _, p_val = stats.mannwhitneyu(fw_int, no_fw_int, alternative="two-sided")
        result["p_value_integrity"] = p_val
    else:
        result["p_value_integrity"] = np.nan

    return result


def analyze_central_purchasing(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
) -> pd.DataFrame:
    """H1: Vergleicht Scores zwischen Zentraleinkauf und Einzelvergabestellen.

    is_central = B_ON_BEHALF=Y ODER B_AWARDED_BY_CENTRAL_BODY=Y.
    Mann-Whitney-U-Test fuer ind_4 und ind_6.
    """
    cols = ["ID_NOTICE_CAN", "B_ON_BEHALF", "B_AWARDED_BY_CENTRAL_BODY"]
    merged = scores.merge(meta[cols], on="ID_NOTICE_CAN")
    merged["is_central"] = (
        (merged["B_ON_BEHALF"].str.upper() == "Y")
        | (merged["B_AWARDED_BY_CENTRAL_BODY"].str.upper() == "Y")
    )

    groups = []
    for is_c, grp in merged.groupby("is_central"):
        row = {
            "is_central": is_c,
            "group": "Zentraleinkauf" if is_c else "Einzelvergabestelle",
            "count": len(grp),
            "mean_ind4": grp["ind_4_repeat_winner"].mean(),
            "mean_ind6": grp["ind_6_contract_splitting"].mean(),
            "mean_integrity": grp["integrity_index"].mean(),
        }
        groups.append(row)

    result = pd.DataFrame(groups)

    # Mann-Whitney fuer ind_4
    c_ind4 = merged.loc[merged["is_central"], "ind_4_repeat_winner"].dropna()
    nc_ind4 = merged.loc[~merged["is_central"], "ind_4_repeat_winner"].dropna()
    if len(c_ind4) > 0 and len(nc_ind4) > 0:
        _, p = stats.mannwhitneyu(c_ind4, nc_ind4, alternative="two-sided")
        result["p_value_ind4"] = p
    else:
        result["p_value_ind4"] = np.nan

    # Mann-Whitney fuer ind_6
    c_ind6 = merged.loc[merged["is_central"], "ind_6_contract_splitting"].dropna()
    nc_ind6 = merged.loc[~merged["is_central"], "ind_6_contract_splitting"].dropna()
    if len(c_ind6) > 0 and len(nc_ind6) > 0:
        _, p = stats.mannwhitneyu(c_ind6, nc_ind6, alternative="two-sided")
        result["p_value_ind6"] = p
    else:
        result["p_value_ind6"] = np.nan

    return result


def analyze_lot_award_splitting(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
) -> pd.DataFrame:
    """H3: Trennt Losvergaben von echtem Splitting.

    Kategorien:
    - single_award: NUMBER_AWARDS <= 1
    - lot_award: NUMBER_AWARDS == LOTS_NUMBER (regulaere Losvergabe)
    - excess_award: NUMBER_AWARDS > LOTS_NUMBER (mehr Zuschlaege als Lose)
    """
    cols = ["ID_NOTICE_CAN", "NUMBER_AWARDS", "LOTS_NUMBER"]
    merged = scores.merge(meta[cols], on="ID_NOTICE_CAN")

    def _categorize(row):
        na = row.get("NUMBER_AWARDS", 1)
        lots = row.get("LOTS_NUMBER", 1)
        if pd.isna(na) or na <= 1:
            return "single_award"
        if not pd.isna(lots) and na > lots:
            return "excess_award"
        return "lot_award"

    merged["category"] = merged.apply(_categorize, axis=1)

    groups = []
    for cat, grp in merged.groupby("category"):
        groups.append({
            "category": cat,
            "count": len(grp),
            "mean_ind6": grp["ind_6_contract_splitting"].mean(),
            "mean_integrity": grp["integrity_index"].mean(),
        })

    result = pd.DataFrame(groups)

    # Kruskal-Wallis-Test (3 Gruppen)
    group_scores = [
        g["ind_6_contract_splitting"].dropna().values
        for _, g in merged.groupby("category")
    ]
    group_scores = [g for g in group_scores if len(g) > 0]
    if len(group_scores) >= 2:
        _, p = stats.kruskal(*group_scores)
        result["p_value_kruskal"] = p
    else:
        result["p_value_kruskal"] = np.nan

    return result


def analyze_award_criteria(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
) -> pd.DataFrame:
    """H2: Crosstab CRIT_CODE x Single-Bidder.

    Hypothese: L (nur Preis) + Single Bidder = hoechstes Integritaetsrisiko.
    Berechnet Chi-Quadrat-Test fuer Unabhaengigkeit.
    """
    cols = ["ID_NOTICE_CAN", "CRIT_CODE", "NUMBER_OFFERS"]
    merged = scores.merge(meta[cols], on="ID_NOTICE_CAN")
    merged = merged.dropna(subset=["CRIT_CODE", "NUMBER_OFFERS"])
    merged["is_single_bidder"] = merged["NUMBER_OFFERS"] == 1

    # Nur L und M behalten (andere Codes sind selten/unklar)
    merged = merged[merged["CRIT_CODE"].isin(["L", "M"])]

    groups = []
    for (crit, single), grp in merged.groupby(["CRIT_CODE", "is_single_bidder"]):
        groups.append({
            "crit_code": crit,
            "is_single_bidder": single,
            "count": len(grp),
            "mean_integrity": grp["integrity_index"].mean(),
            "mean_ind1": (
                grp["ind_1_single_bidder"].mean()
                if "ind_1_single_bidder" in grp
                else np.nan
            ),
        })

    result = pd.DataFrame(groups)

    # Chi-Quadrat: Sind L-Vergaben haeufiger Single-Bidder?
    contingency = pd.crosstab(merged["CRIT_CODE"], merged["is_single_bidder"])
    if contingency.shape == (2, 2):
        chi2, p, _, _ = stats.chi2_contingency(contingency)
        result["chi2"] = chi2
        result["p_value_chi2"] = p
    else:
        result["chi2"] = np.nan
        result["p_value_chi2"] = np.nan

    return result


def analyze_bidder_groups(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
) -> pd.DataFrame:
    """H4: Vergleicht Bietergemeinschaften vs. Einzelbieter.

    Prueft ob Bietergemeinschaften hoehere NUMBER_OFFERS haben
    und ob Ind 1 (Single Bidder) bei Gruppen anders verteilt ist.
    """
    cols = ["ID_NOTICE_CAN", "B_AWARDED_TO_A_GROUP", "NUMBER_OFFERS"]
    merged = scores.merge(meta[cols], on="ID_NOTICE_CAN")
    merged = merged.dropna(subset=["B_AWARDED_TO_A_GROUP"])
    merged["is_group"] = merged["B_AWARDED_TO_A_GROUP"].str.upper() == "Y"

    groups = []
    for is_g, grp in merged.groupby("is_group"):
        groups.append({
            "is_group": is_g,
            "group": "Bietergemeinschaft" if is_g else "Einzelbieter",
            "count": len(grp),
            "mean_ind1": grp["ind_1_single_bidder"].mean(),
            "mean_offers": grp["NUMBER_OFFERS"].mean(),
            "single_bidder_rate": (grp["NUMBER_OFFERS"] == 1).mean(),
            "mean_integrity": grp["integrity_index"].mean(),
        })

    result = pd.DataFrame(groups)

    # Mann-Whitney fuer NUMBER_OFFERS
    g_offers = merged.loc[merged["is_group"], "NUMBER_OFFERS"].dropna()
    ng_offers = merged.loc[~merged["is_group"], "NUMBER_OFFERS"].dropna()
    if len(g_offers) > 0 and len(ng_offers) > 0:
        _, p = stats.mannwhitneyu(g_offers, ng_offers, alternative="two-sided")
        result["p_value_offers"] = p
    else:
        result["p_value_offers"] = np.nan

    return result


def analyze_eu_funds(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
) -> pd.DataFrame:
    """H5: Vergleicht EU-kofinanzierte vs. nationale Vergaben.

    Erwartet: EU-gefuerderte haben niedrigere Scores (strengere Pruefung).
    Berechnet Effektgroesse (Cohen's d) und Mann-Whitney pro Indikator.
    """
    merged = scores.merge(
        meta[["ID_NOTICE_CAN", "B_EU_FUNDS"]], on="ID_NOTICE_CAN"
    )
    merged = merged.dropna(subset=["B_EU_FUNDS"])
    merged["is_eu_funded"] = merged["B_EU_FUNDS"].str.upper() == "Y"

    ind_cols = [c for c in IND_COLS if c in merged.columns]

    groups = []
    for is_eu, grp in merged.groupby("is_eu_funded"):
        row = {
            "is_eu_funded": is_eu,
            "group": "EU-kofinanziert" if is_eu else "National",
            "count": len(grp),
            "mean_integrity": grp["integrity_index"].mean(),
        }
        for col in ind_cols:
            row[f"mean_{col}"] = grp[col].mean()
        groups.append(row)

    result = pd.DataFrame(groups)

    # Mann-Whitney pro Indikator
    for col in ind_cols:
        eu_vals = merged.loc[merged["is_eu_funded"], col].dropna()
        nat_vals = merged.loc[~merged["is_eu_funded"], col].dropna()
        if len(eu_vals) > 0 and len(nat_vals) > 0:
            _, p = stats.mannwhitneyu(eu_vals, nat_vals, alternative="two-sided")
            result[f"p_{col}"] = p
        else:
            result[f"p_{col}"] = np.nan

    return result


def analyze_context_flags(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    flags: list[str] | None = None,
) -> pd.DataFrame:
    """H7/H8: Generische Flag-Analyse (Y/N Spalten vs. Score).

    Berechnet Mann-Whitney pro Flag x integrity_index.
    """
    if flags is None:
        flags = ["B_ELECTRONIC_AUCTION", "B_SUBCONTRACTED"]

    rows = []
    for flag in flags:
        if flag not in meta.columns:
            continue
        merged = scores.merge(meta[["ID_NOTICE_CAN", flag]], on="ID_NOTICE_CAN")
        merged = merged.dropna(subset=[flag])
        merged["_flag"] = merged[flag].str.upper() == "Y"

        for val, grp in merged.groupby("_flag"):
            rows.append({
                "flag_name": flag,
                "flag_value": val,
                "count": len(grp),
                "mean_integrity": grp["integrity_index"].mean(),
                "mean_ind1": (
                    grp["ind_1_single_bidder"].mean()
                    if "ind_1_single_bidder" in grp
                    else np.nan
                ),
            })

        # Mann-Whitney
        y_vals = merged.loc[merged["_flag"], "integrity_index"].dropna()
        n_vals = merged.loc[~merged["_flag"], "integrity_index"].dropna()
        if len(y_vals) > 0 and len(n_vals) > 0:
            _, p = stats.mannwhitneyu(y_vals, n_vals, alternative="two-sided")
            for r in rows[-2:]:
                r["p_value_integrity"] = p

    return pd.DataFrame(rows)


def analyze_geographic_proximity(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    plz_prefix_len: int = 2,
) -> pd.DataFrame:
    """H9: Vergleicht lokale vs. entfernte Vergaben anhand PLZ-Praefix.

    same_plz_prefix = Buyer und Supplier teilen die ersten N Ziffern der PLZ.
    Hypothese: Lokale Vergabe = Normalfall im Bau → niedrigere Scores.
    """
    cols = ["ID_NOTICE_CAN", "CAE_POSTAL_CODE", "WIN_POSTAL_CODE"]
    merged = scores.merge(meta[cols], on="ID_NOTICE_CAN")
    merged = merged.dropna(subset=["CAE_POSTAL_CODE", "WIN_POSTAL_CODE"])

    merged["cae_prefix"] = merged["CAE_POSTAL_CODE"].astype(str).str[:plz_prefix_len]
    merged["win_prefix"] = merged["WIN_POSTAL_CODE"].astype(str).str[:plz_prefix_len]
    merged["same_plz_prefix"] = merged["cae_prefix"] == merged["win_prefix"]

    groups = []
    for same, grp in merged.groupby("same_plz_prefix"):
        groups.append({
            "same_plz_prefix": same,
            "group": "Lokal" if same else "Entfernt",
            "count": len(grp),
            "mean_integrity": grp["integrity_index"].mean(),
        })

    result = pd.DataFrame(groups)

    # Mann-Whitney
    local = merged.loc[merged["same_plz_prefix"], "integrity_index"].dropna()
    remote = merged.loc[~merged["same_plz_prefix"], "integrity_index"].dropna()
    if len(local) > 0 and len(remote) > 0:
        _, p = stats.mannwhitneyu(local, remote, alternative="two-sided")
        result["p_value"] = p
    else:
        result["p_value"] = np.nan

    return result


# --- Phase 3: Cross-Indikator-Interaktionen ---


def compute_lowball_amendment_interaction(
    scores: pd.DataFrame,
    top_n: int | None = None,
) -> pd.DataFrame:
    """Interaktionsterm: Ind 5 (Preis) x Ind 8 (Nachtraege).

    Low-Ball + hohe Nachtraege = klassischer Risiko-Indikator in der Vergabeforschung.
    interaction_score = ind_5 * ind_8.
    """
    df = scores[
        [
            "ID_NOTICE_CAN",
            "ind_5_price_anomaly",
            "ind_8_contract_amendments",
            "integrity_index",
        ]
    ].copy()
    df = df.dropna(subset=["ind_5_price_anomaly", "ind_8_contract_amendments"])
    df["interaction_score"] = (
        df["ind_5_price_anomaly"] * df["ind_8_contract_amendments"]
    )
    df = df.sort_values("interaction_score", ascending=False)

    if top_n is not None:
        df = df.head(top_n)

    return df.reset_index(drop=True)


def analyze_single_bidder_by_procedure(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
) -> pd.DataFrame:
    """Interaktion Ind 1 x Ind 3: Single Bidder nach Verfahrenstyp.

    Single Bidder bei OPE = auffaellig.
    Single Bidder bei AWP/NOC = erwartet (legal).
    """
    merged = scores.merge(
        meta[["ID_NOTICE_CAN", "TOP_TYPE", "NUMBER_OFFERS"]],
        on="ID_NOTICE_CAN",
    )
    merged = merged.dropna(subset=["TOP_TYPE", "NUMBER_OFFERS"])
    merged["is_single"] = merged["NUMBER_OFFERS"] == 1

    groups = []
    for proc, grp in merged.groupby("TOP_TYPE"):
        groups.append({
            "procedure": proc,
            "count": len(grp),
            "single_bidder_rate": grp["is_single"].mean(),
            "mean_ind1": grp["ind_1_single_bidder"].mean(),
            "mean_integrity": grp["integrity_index"].mean(),
        })

    result = pd.DataFrame(groups).sort_values(
        "single_bidder_rate", ascending=False
    )

    # Chi-Quadrat: Ist Single-Bidder-Rate abhaengig vom Verfahren?
    contingency = pd.crosstab(merged["TOP_TYPE"], merged["is_single"])
    if contingency.shape[0] >= 2 and contingency.shape[1] == 2:
        chi2, p, _, _ = stats.chi2_contingency(contingency)
        result["chi2"] = chi2
        result["p_value_chi2"] = p

    return result.reset_index(drop=True)


# --- Phase 5: Lead-Vertiefung ---


def clean_pairs_from_confounders(
    pairs: pd.DataFrame,
    meta: pd.DataFrame,
    framework_threshold: float = 0.5,
    central_threshold: float = 0.5,
) -> pd.DataFrame:
    """Lead 3: Annotiert Buyer-Supplier-Paare mit Confounder-Anteilen.

    Fuer jedes Paar: Welcher Anteil der Vergaben ist Rahmenvereinbarung?
    Welcher Anteil ist Zentraleinkauf? Flags fuer Filterung.
    """
    result = pairs.copy()

    # Spalten-Mapping: find_suspicious_pairs liefert CAE_NAME/WIN_NAME
    pair_buyer_col = "buyer" if "buyer" in result.columns else "CAE_NAME"
    pair_supplier_col = "supplier" if "supplier" in result.columns else "WIN_NAME"

    # Nutze resolved Names wenn vorhanden
    buyer_col = (
        "CAE_NAME_RESOLVED" if "CAE_NAME_RESOLVED" in meta.columns else "CAE_NAME"
    )
    supplier_col = (
        "WIN_NAME_RESOLVED" if "WIN_NAME_RESOLVED" in meta.columns else "WIN_NAME"
    )

    pct_framework_list = []
    pct_central_list = []

    for _, row in result.iterrows():
        pair_mask = (meta[buyer_col] == row[pair_buyer_col]) & (
            meta[supplier_col] == row[pair_supplier_col]
        )
        pair_records = meta.loc[pair_mask]

        if len(pair_records) == 0:
            pct_framework_list.append(np.nan)
            pct_central_list.append(np.nan)
            continue

        # Framework-Anteil
        if "B_FRA_AGREEMENT" in pair_records.columns:
            pct_fw = (pair_records["B_FRA_AGREEMENT"].str.upper() == "Y").mean()
        else:
            pct_fw = 0.0
        pct_framework_list.append(pct_fw)

        # Zentraleinkauf-Anteil
        is_central = pd.Series(False, index=pair_records.index)
        if "B_ON_BEHALF" in pair_records.columns:
            is_central = is_central | (
                pair_records["B_ON_BEHALF"].str.upper() == "Y"
            )
        if "B_AWARDED_BY_CENTRAL_BODY" in pair_records.columns:
            is_central = is_central | (
                pair_records["B_AWARDED_BY_CENTRAL_BODY"].str.upper() == "Y"
            )
        pct_central_list.append(is_central.mean())

    result["pct_framework"] = pct_framework_list
    result["pct_central"] = pct_central_list
    result["is_framework_driven"] = result["pct_framework"] >= framework_threshold
    result["is_central_driven"] = result["pct_central"] >= central_threshold
    result["is_clean"] = ~result["is_framework_driven"] & ~result["is_central_driven"]

    return result


def enrich_ope_sample(
    sample: pd.DataFrame,
    fetch_texts: bool = True,
) -> pd.DataFrame:
    """Lead 6: Bereitet OPE-Stichprobe fuer manuelle Klassifikation vor.

    Fuegt Spalten hinzu: classification (unreviewed/plausible/artifact/unclear),
    notes (Freitext), has_framework, title_text.
    """
    result = sample.copy()
    result["classification"] = "unreviewed"
    result["notes"] = ""
    result["has_framework"] = False
    result["title_text"] = ""

    if fetch_texts:
        from scripts.enrichment.ted_fulltext import (
            check_framework_agreement,
            extract_notice_text,
            fetch_notice_detail,
        )

        for idx, row in result.iterrows():
            notice_id = str(row["ID_NOTICE_CAN"])
            detail = fetch_notice_detail(notice_id)
            if detail is not None:
                result.at[idx, "has_framework"] = check_framework_agreement(detail)
                result.at[idx, "title_text"] = extract_notice_text(detail)[:500]

    return result


# --- Phase 6: Haertung ---


def harden_all_findings(
    findings: dict[str, dict],
    n_tests: int = 9,
    alpha: float = 0.05,
) -> pd.DataFrame:
    """Haertet alle Findings: Bonferroni-Korrektur + Effektgroessen-Bewertung.

    findings: {"H1_name": {"p_value": float, "effect_size": float}, ...}
    """
    rows = []
    for name, vals in findings.items():
        p = vals.get("p_value", np.nan)
        d = vals.get("effect_size", np.nan)
        bonf_p = min(p * n_tests, 1.0) if not pd.isna(p) else np.nan

        rows.append({
            "hypothesis": name,
            "raw_p": p,
            "bonferroni_p": bonf_p,
            "effect_size": d,
            "significant_after_correction": (
                bonf_p < alpha if not pd.isna(bonf_p) else False
            ),
            "effect_magnitude": (
                "large"
                if d >= 0.2
                else "medium"
                if d >= 0.1
                else "small"
                if d >= 0.05
                else "negligible"
            )
            if not pd.isna(d)
            else "unknown",
        })

    return pd.DataFrame(rows).sort_values("bonferroni_p")


# --- Flanke 1: PH-Indikator-Korrelation ---


def analyze_placeholder_indicator_correlation(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    threshold: float = 100.0,
) -> pd.DataFrame:
    """Vergleicht Indikator-Scores zwischen PH und Nicht-PH Auftraegen.

    Berechnet Mann-Whitney U und Cohen's d pro Indikator.
    Bonferroni-Korrektur fuer die Anzahl getesteter Indikatoren.

    Args:
        scores: DataFrame mit ID_NOTICE_CAN + ind_*-Spalten
        meta: DataFrame mit ID_NOTICE_CAN + VALUE_EURO
        threshold: Platzhalter-Schwelle (VALUE_EURO < threshold = PH)

    Returns:
        DataFrame mit Spalten: indicator, mean_ph, mean_non_ph, diff,
        mannwhitney_p, p_bonferroni, cohens_d, n_ph, n_non_ph
    """
    merged = scores.merge(
        meta[["ID_NOTICE_CAN", "VALUE_EURO"]], on="ID_NOTICE_CAN"
    )
    # Nur Notices mit bekanntem VALUE_EURO
    merged = merged[merged["VALUE_EURO"].notna()].copy()
    merged["is_ph"] = merged["VALUE_EURO"] < threshold

    ph_group = merged[merged["is_ph"]]
    non_ph_group = merged[~merged["is_ph"]]

    if len(ph_group) == 0 or len(non_ph_group) == 0:
        return pd.DataFrame(columns=[
            "indicator", "mean_ph", "mean_non_ph", "diff",
            "mannwhitney_p", "p_bonferroni", "cohens_d", "n_ph", "n_non_ph",
        ])

    ind_cols = [c for c in IND_COLS if c in scores.columns]
    rows = []

    for col in ind_cols:
        ph_vals = ph_group[col].dropna()
        non_ph_vals = non_ph_group[col].dropna()

        if len(ph_vals) < 2 or len(non_ph_vals) < 2:
            rows.append({
                "indicator": col,
                "mean_ph": ph_vals.mean() if len(ph_vals) > 0 else np.nan,
                "mean_non_ph": non_ph_vals.mean() if len(non_ph_vals) > 0 else np.nan,
                "diff": np.nan,
                "mannwhitney_p": np.nan,
                "p_bonferroni": np.nan,
                "cohens_d": np.nan,
                "n_ph": len(ph_vals),
                "n_non_ph": len(non_ph_vals),
            })
            continue

        mean_ph = ph_vals.mean()
        mean_non = non_ph_vals.mean()

        _, p_val = stats.mannwhitneyu(
            ph_vals, non_ph_vals, alternative="two-sided"
        )

        # Cohen's d: positiv wenn PH hoeher
        pooled_std = np.sqrt(
            (ph_vals.var(ddof=1) * (len(ph_vals) - 1)
             + non_ph_vals.var(ddof=1) * (len(non_ph_vals) - 1))
            / (len(ph_vals) + len(non_ph_vals) - 2)
        )
        d = (mean_ph - mean_non) / pooled_std if pooled_std > 0 else 0.0

        rows.append({
            "indicator": col,
            "mean_ph": mean_ph,
            "mean_non_ph": mean_non,
            "diff": mean_ph - mean_non,
            "mannwhitney_p": p_val,
            "p_bonferroni": np.nan,  # Wird unten gesetzt
            "cohens_d": d,
            "n_ph": len(ph_vals),
            "n_non_ph": len(non_ph_vals),
        })

    result = pd.DataFrame(rows)

    # Bonferroni-Korrektur
    n_tests = result["mannwhitney_p"].notna().sum()
    if n_tests > 0:
        result["p_bonferroni"] = result["mannwhitney_p"].apply(
            lambda p: min(p * n_tests, 1.0) if pd.notna(p) else np.nan
        )

    return result


def analyze_criteria_procedure_interaction(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
) -> dict:
    """CRIT_CODE x TOP_TYPE Interaktion auf NUMBER_OFFERS.

    Gruppen: Kombination aus CRIT_CODE (L/M) und TOP_TYPE (OPE/NIC).
    Kruskal-Wallis + paarweise Mann-Whitney (Bonferroni).

    Returns: dict mit groups (DataFrame), kruskal_p, pairwise (list of dicts)
    """
    df = scores.merge(meta, on="ID_NOTICE_CAN", how="inner")
    df = df[df["CRIT_CODE"].isin(["L", "M"]) & df["TOP_TYPE"].isin(["OPE", "NIC"])].copy()
    df = df.dropna(subset=["NUMBER_OFFERS"])

    df["group"] = df["CRIT_CODE"] + "_" + df["TOP_TYPE"]

    # Gruppen-Statistiken
    group_stats = []
    for name, grp in df.groupby("group"):
        group_stats.append({
            "group": name,
            "n": len(grp),
            "mean_offers": float(grp["NUMBER_OFFERS"].mean()),
            "median_offers": float(grp["NUMBER_OFFERS"].median()),
            "single_bidder_rate": float((grp["NUMBER_OFFERS"] == 1).mean()),
        })
    groups_df = pd.DataFrame(group_stats)

    # Kruskal-Wallis ueber alle Gruppen
    group_samples = [grp["NUMBER_OFFERS"].values for _, grp in df.groupby("group")]
    if len(group_samples) >= 2:
        _, kruskal_p = stats.kruskal(*group_samples)
    else:
        kruskal_p = np.nan

    # Paarweise Mann-Whitney mit Bonferroni
    group_names = sorted(df["group"].unique())
    pairs = list(itertools.combinations(group_names, 2))
    n_pairs = len(pairs)

    pairwise = []
    for g1, g2 in pairs:
        s1 = df[df["group"] == g1]["NUMBER_OFFERS"]
        s2 = df[df["group"] == g2]["NUMBER_OFFERS"]
        if len(s1) < 2 or len(s2) < 2:
            continue
        _, p_val = stats.mannwhitneyu(s1, s2, alternative="two-sided")
        pairwise.append({
            "group_1": g1, "group_2": g2,
            "mean_diff": float(s1.mean() - s2.mean()),
            "p_value": float(p_val),
            "p_corrected": min(float(p_val) * n_pairs, 1.0),
        })

    return {"groups": groups_df, "kruskal_p": float(kruskal_p), "pairwise": pairwise}


def analyze_criteria_temporal(
    meta: pd.DataFrame,
) -> pd.DataFrame:
    """CRIT_CODE Verteilung ueber Zeit.

    Pro YEAR: Anteil L, Anteil M, N, mean NUMBER_OFFERS pro Code.
    Spearman-Korrelation YEAR x pct_L als Trend-Test.

    Returns: DataFrame + trend_rho, trend_p als attrs
    """
    df = meta[meta["CRIT_CODE"].isin(["L", "M"])].copy()
    df = df.dropna(subset=["YEAR", "NUMBER_OFFERS"])

    rows = []
    for year, grp in df.groupby("YEAR"):
        n_total = len(grp)
        n_l = (grp["CRIT_CODE"] == "L").sum()
        n_m = (grp["CRIT_CODE"] == "M").sum()
        rows.append({
            "year": int(year),
            "n": n_total,
            "pct_L": n_l / n_total if n_total > 0 else 0.0,
            "pct_M": n_m / n_total if n_total > 0 else 0.0,
            "mean_offers_L": float(grp[grp["CRIT_CODE"] == "L"]["NUMBER_OFFERS"].mean())
            if n_l > 0 else np.nan,
            "mean_offers_M": float(grp[grp["CRIT_CODE"] == "M"]["NUMBER_OFFERS"].mean())
            if n_m > 0 else np.nan,
        })

    result = pd.DataFrame(rows)

    # Trend-Test: Spearman-Korrelation YEAR x pct_L
    if len(result) >= 3:
        rho, p = stats.spearmanr(result["year"], result["pct_L"])
        result.attrs["trend_rho"] = float(rho)
        result.attrs["trend_p"] = float(p)
    else:
        result.attrs["trend_rho"] = 0.0
        result.attrs["trend_p"] = 1.0

    return result


def analyze_criteria_matched(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    caliper: float = 0.2,
    seed: int = 42,
) -> dict:
    """PSM fuer CRIT_CODE Effekt auf NUMBER_OFFERS.

    Treatment: CRIT_CODE == "L". Control: CRIT_CODE == "M".
    Importiert compute_psm_ate() aus h4_causal.

    Returns: ate, n_matched, match_rate, cohens_d, balance (DataFrame)
    """
    from scripts.analysis.h4_causal import (
        _compute_smd,
        compute_psm_ate,
    )

    df = scores.merge(meta, on="ID_NOTICE_CAN", how="inner")
    df = df[df["CRIT_CODE"].isin(["L", "M"])].copy()
    df = df.dropna(subset=["NUMBER_OFFERS"])

    # Treatment-Variable: L = Treatment
    df["is_L"] = df["CRIT_CODE"] == "L"

    # Kontrollvariablen vorbereiten
    if "VALUE_EURO" in df.columns:
        df["log_value"] = np.log1p(df["VALUE_EURO"].fillna(0).astype(float))
    if "CPV" in df.columns:
        df["cpv_div"] = df["CPV"].astype(str).str[:5]
    if "TAL_LOCATION_NUTS" in df.columns:
        df["nuts2"] = df["TAL_LOCATION_NUTS"].astype(str).str[:3]

    psm = compute_psm_ate(
        df,
        outcome_col="NUMBER_OFFERS",
        treatment_col="is_L",
        caliper=caliper,
        seed=seed,
    )

    # Balance-Check
    balance_covs = [c for c in ["log_value", "YEAR"] if c in df.columns]
    balance_rows = []
    for cov in balance_covs:
        vals = pd.to_numeric(df[cov], errors="coerce")
        smd = _compute_smd(vals[df["is_L"]].dropna(), vals[~df["is_L"]].dropna())
        balance_rows.append({"covariate": cov, "smd_before": smd})

    return {
        "ate": psm["ate"],
        "n_matched": psm["n_matched"],
        "match_rate": psm["match_rate"],
        "cohens_d": psm["cohens_d"],
        "balance": pd.DataFrame(balance_rows),
    }
