"""Entity-Resolution-Validierung: Stichprobe, Precision, Sensitivitaet.

Validiert das Fuzzy-Matching (Threshold 85) durch:
1. Manuelle Stichprobe von 100 Merge-Paaren -> Precision schaetzen
2. Threshold-Sensitivitaetsanalyse (80/85/90/95) -> Stabilitaet pruefen
"""

import math

import pandas as pd

from scripts.utils.entity_resolution import cluster_names


def select_merge_sample(
    mapping: pd.DataFrame,
    n: int = 100,
    seed: int = 42,
) -> pd.DataFrame:
    """Zieht Stichprobe von Merge-Paaren (raw_name != canonical_name).

    Args:
        mapping: DataFrame mit raw_name, canonical_name, canonical_id
        n: Anzahl gewuenschter Paare
        seed: Zufallsseed

    Returns:
        DataFrame mit Merge-Paaren
    """
    merges = mapping[mapping["raw_name"] != mapping["canonical_name"]].copy()

    if len(merges) == 0:
        return pd.DataFrame(columns=mapping.columns)

    if len(merges) <= n:
        return merges.reset_index(drop=True)

    return merges.sample(n=n, random_state=seed).reset_index(drop=True)


def compute_precision_ci(
    labels: list[bool],
    confidence: float = 0.95,
) -> dict:
    """Berechnet Precision mit Wilson-Konfidenzintervall.

    Args:
        labels: Liste von True (True Positive) / False (False Positive)
        confidence: Konfidenzniveau (default 0.95)

    Returns:
        dict mit precision, ci_lower, ci_upper, n

    Raises:
        ValueError: Wenn labels leer
    """
    if not labels:
        raise ValueError("Labels darf nicht leer sein")

    from scipy import stats

    n = len(labels)
    tp = sum(labels)
    p_hat = tp / n

    # Wilson-Intervall
    z = stats.norm.ppf(1 - (1 - confidence) / 2)
    denominator = 1 + z**2 / n
    center = (p_hat + z**2 / (2 * n)) / denominator
    spread = z * math.sqrt((p_hat * (1 - p_hat) + z**2 / (4 * n)) / n) / denominator

    return {
        "precision": p_hat,
        "ci_lower": max(0.0, center - spread),
        "ci_upper": min(1.0, center + spread),
        "n": n,
        "n_tp": tp,
        "n_fp": n - tp,
    }


def compute_precision_with_labels(
    classified_path: str,
) -> dict:
    """Berechnet Precision aus manuell klassifizierter CSV.

    Erwartet CSV mit Spalte 'manual_label' (TP/FP/UNCLEAR).
    UNCLEAR wird konservativ als FP gezaehlt.

    Args:
        classified_path: Pfad zur klassifizierten CSV

    Returns:
        dict mit precision, ci_lower, ci_upper, n, n_tp, n_fp, n_unclear
    """
    df = pd.read_csv(classified_path)

    if "manual_label" not in df.columns:
        raise ValueError("Spalte 'manual_label' fehlt in CSV")

    # UNCLEAR konservativ als FP zaehlen
    labels = [row == "TP" for row in df["manual_label"]]
    n_unclear = int((df["manual_label"] == "UNCLEAR").sum())

    result = compute_precision_ci(labels)
    result["n_unclear"] = n_unclear
    return result


def run_threshold_sensitivity(
    names: list[str],
    thresholds: list[int] | None = None,
) -> pd.DataFrame:
    """Sensitivitaetsanalyse: Cluster-Anzahl bei verschiedenen Thresholds.

    Args:
        names: Liste von Organisationsnamen
        thresholds: Liste von Schwellenwerten (default: [80, 85, 90, 95])

    Returns:
        DataFrame mit threshold, n_input, n_clusters, reduction_pct
    """
    if thresholds is None:
        thresholds = [80, 85, 90, 95]

    rows = []
    n_input = len(set(names))

    for threshold in sorted(thresholds):
        result = cluster_names(names, threshold=threshold)
        rows.append({
            "threshold": threshold,
            "n_input": result.n_input,
            "n_clusters": result.n_clusters,
            "reduction_pct": 1 - result.n_clusters / result.n_input if result.n_input > 0 else 0.0,
        })

    return pd.DataFrame(rows)
