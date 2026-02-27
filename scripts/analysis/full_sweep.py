"""Full Sweep: Confounder-Bereinigung, neue Hypothesen, Interaktionsterme.

Phase 1: Confounder (H1, H3, H6)
Phase 2: Neue Hypothesen (H2, H4, H5, H7, H8, H9)
Phase 3: Cross-Indikator-Interaktionen
"""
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
