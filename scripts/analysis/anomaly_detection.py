"""ML-basierte Anomaly Detection fuer Integritaets-Indikatoren.

Ergaenzt den linearen Score um multivariate Ausreisser-Erkennung.
Explorativ — Findings muessen gegen Base-Rate gehaertet werden.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

from scripts.analysis.cluster_investigation import IND_COLS


def fit_isolation_forest(
    scores: pd.DataFrame,
    contamination: float = 0.05,
    random_state: int = 42,
) -> pd.DataFrame:
    """Isolation Forest auf 7-Indikator-Vektor.

    NaN-Werte werden mit Spalten-Median imputiert.
    Gibt DataFrame mit is_anomaly (bool) und anomaly_score (float) zurueck.
    """
    ind_cols = [c for c in IND_COLS if c in scores.columns]
    feature_df = scores[ind_cols].copy()

    # Median-Imputation fuer NaN
    for col in ind_cols:
        median_val = feature_df[col].median()
        feature_df[col] = feature_df[col].fillna(
            median_val if not pd.isna(median_val) else 0.0
        )

    model = IsolationForest(
        contamination=contamination,
        random_state=random_state,
        n_estimators=200,
    )
    predictions = model.fit_predict(feature_df.values)
    raw_scores = model.decision_function(feature_df.values)

    result = scores[["ID_NOTICE_CAN", "integrity_index"]].copy()
    result["is_anomaly"] = predictions == -1
    # Hoeher = anomaler (sklearn Convention invertiert)
    result["anomaly_score"] = -raw_scores

    # Indikator-Werte fuer Interpretation
    for col in ind_cols:
        result[col] = scores[col].values

    return result.sort_values("anomaly_score", ascending=False).reset_index(drop=True)


def compare_if_vs_linear(
    scores: pd.DataFrame,
    contamination: float = 0.05,
    random_state: int = 42,
) -> pd.DataFrame:
    """Vergleicht Isolation-Forest-Ranking mit linearem integrity_index.

    discrepancy = linear_rank - if_rank (positiv = IF findet auffaelliger als linear).
    """
    if_result = fit_isolation_forest(scores, contamination, random_state)
    if_result["if_rank"] = (
        if_result["anomaly_score"]
        .rank(ascending=False, method="min")
        .astype(int)
    )
    if_result["linear_rank"] = (
        if_result["integrity_index"]
        .rank(ascending=False, method="min")
        .astype(int)
    )
    if_result["discrepancy"] = if_result["linear_rank"] - if_result["if_rank"]

    return if_result.sort_values("discrepancy", ascending=False).reset_index(
        drop=True
    )
