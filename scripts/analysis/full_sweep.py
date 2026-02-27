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
