# scripts/analysis/bunching.py
"""Kleven/Waseem (2013) Bunching-Estimator mit Integration Constraint.

Referenz: Kleven, H. J., & Waseem, M. (2013). QJE, 128(2), 669-723.
Fixes gegenueber Notebook-Version:
- A-01: Integration Constraint (iterativer Algorithmus)
- A-02: Residual-Bootstrap als Alternative
- A-04: Percentile-basierter p-Wert + Normalitaetstest
- D-01: np.polynomial statt np.polyfit (numerisch stabiler)
- D-02: np.linspace statt np.arange (kein Float-Artefakt)
- D-03: Keine redundanten Keys
"""
import numpy as np
import pandas as pd
from numpy.polynomial import polynomial as P
from scipy import stats


def _fit_counterfactual(
    bin_centers: np.ndarray,
    counts: np.ndarray,
    included_mask: np.ndarray,
    poly_degree: int,
) -> np.ndarray:
    """Polynom-Fit auf Bins ausserhalb des Bunching-Bereichs.

    Verwendet numpy.polynomial (stabiler als np.polyfit / Vandermonde).
    """
    coeffs = P.polyfit(bin_centers[included_mask], counts[included_mask], poly_degree)
    counterfactual = P.polyval(bin_centers, coeffs)
    return np.maximum(counterfactual, 0)


def _apply_integration_constraint(
    bin_centers: np.ndarray,
    counts: np.ndarray,
    included_mask: np.ndarray,
    excluded_mask: np.ndarray,
    poly_degree: int,
    max_iterations: int = 20,
    tolerance: float = 1.0,
) -> np.ndarray:
    """Iterativer Algorithmus fuer Integration Constraint (Kleven/Waseem 2013).

    Stellt sicher, dass die Gesamtmasse der kontrafaktischen Verteilung
    gleich der beobachteten Gesamtmasse ist. Iteriert ueber den
    Bunching-Bereich: Differenz zwischen beobachtet und kontrafaktisch
    wird gleichmaessig auf die nicht-excludierten Bins verteilt.
    """
    observed_total = float(counts.sum())

    # Erster Fit auf die included Bins
    counterfactual = _fit_counterfactual(bin_centers, counts, included_mask, poly_degree)

    # Integration Constraint: Differenz zwischen beobachteter und
    # kontrafaktischer Gesamtmasse wird iterativ ausgeglichen.
    # Kleven/Waseem (2013) Shift-Methode: Kontrafaktische Verteilung
    # gleichmaessig nach oben/unten verschieben bis Massen gleich.
    for _ in range(max_iterations):
        cf_total = float(counterfactual.sum())
        diff = observed_total - cf_total

        if abs(diff) < tolerance:
            break

        # Gleichmaessigen Shift auf ALLE Bins anwenden
        shift = diff / len(counterfactual)
        counterfactual = np.maximum(counterfactual + shift, 0)

    return counterfactual


def bunching_estimator(
    values: pd.Series,
    threshold: float,
    window_pct: float = 0.30,
    bunching_lower_pct: float = -0.10,
    bunching_upper_pct: float = 0.05,
    bin_width: float = 50_000,
    poly_degree: int = 7,
    n_bootstrap: int = 1000,
    random_seed: int = 42,
    bootstrap_method: str = "residual",
) -> dict:
    """Kleven/Waseem (2013) Bunching-Estimator.

    Args:
        values: Auftragswerte (EUR oder normalisiert)
        threshold: Schwellenwert
        window_pct: Fenstergroesse als Anteil des Schwellenwerts (+-)
        bunching_lower_pct: Untere Grenze Bunching-Bereich (relativ)
        bunching_upper_pct: Obere Grenze Bunching-Bereich (relativ)
        bin_width: Bin-Breite
        poly_degree: Polynomgrad fuer kontrafaktische Schaetzung
        n_bootstrap: Anzahl Bootstrap-Iterationen
        random_seed: Seed fuer Reproduzierbarkeit
        bootstrap_method: "residual" (Kleven/Waseem) oder "nonparametric"

    Returns:
        Dict mit excess_mass_ratio, se, ci_lower, ci_upper, p_value,
        p_value_percentile, bootstrap_normality_p, bins, observed_counts,
        counterfactual_counts, excluded_mask, n_window
    """
    local_rng = np.random.default_rng(random_seed)

    # Fenstergrenzen
    lower_bound = threshold * (1 - window_pct)
    upper_bound = threshold * (1 + window_pct)
    excluded_lower = threshold * (1 + bunching_lower_pct)
    excluded_upper = threshold * (1 + bunching_upper_pct)

    # Fenster anwenden
    windowed = values[(values >= lower_bound) & (values <= upper_bound)].dropna().values

    if len(windowed) < 50:
        return {"error": f"Zu wenige Werte im Fenster: {len(windowed)}"}

    # Histogramm — np.linspace statt np.arange (D-02)
    n_bins = max(1, int(round((upper_bound - lower_bound) / bin_width)))
    bin_edges = np.linspace(lower_bound, upper_bound, n_bins + 1)
    counts, bin_edges = np.histogram(windowed, bins=bin_edges)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2

    # Bunching-Bereich maskieren
    excluded_mask = (bin_centers >= excluded_lower) & (bin_centers <= excluded_upper)
    included_mask = ~excluded_mask

    if included_mask.sum() < poly_degree + 1:
        return {"error": f"Zu wenige Bins ausserhalb des Bunching-Bereichs: "
                f"{included_mask.sum()} < {poly_degree + 1}"}

    # Kontrafaktische Verteilung MIT Integration Constraint (A-01)
    counterfactual = _apply_integration_constraint(
        bin_centers, counts, included_mask, excluded_mask, poly_degree
    )

    # Excess Mass
    observed_bunching = float(counts[excluded_mask].sum())
    expected_bunching = float(counterfactual[excluded_mask].sum())
    excess = observed_bunching - expected_bunching
    excess_mass_ratio = excess / expected_bunching if expected_bunching > 0 else 0.0

    # Bootstrap
    bootstrap_ratios = _bootstrap(
        windowed, bin_edges, bin_centers, included_mask, excluded_mask,
        poly_degree, n_bootstrap, local_rng, bootstrap_method,
        counts, counterfactual,
    )

    # Statistiken aus Bootstrap
    if len(bootstrap_ratios) > 10:
        se = float(np.std(bootstrap_ratios))
        ci_lower = float(np.percentile(bootstrap_ratios, 2.5))
        ci_upper = float(np.percentile(bootstrap_ratios, 97.5))

        # z-Test p-Wert
        z_stat = excess_mass_ratio / se if se > 0 else 0.0
        p_value = float(2 * (1 - stats.norm.cdf(abs(z_stat)))) if se > 0 else 1.0

        # Percentile-basierter p-Wert (A-04): Anteil Bootstrap-Ratios jenseits von 0
        if excess_mass_ratio >= 0:
            p_value_pct = float(np.mean(bootstrap_ratios <= 0)) * 2
        else:
            p_value_pct = float(np.mean(bootstrap_ratios >= 0)) * 2
        p_value_pct = min(p_value_pct, 1.0)

        # Normalitaetstest der Bootstrap-Verteilung (A-04)
        if len(bootstrap_ratios) >= 20:
            sample_size = min(len(bootstrap_ratios), 5000)
            _, normality_p = stats.shapiro(
                local_rng.choice(bootstrap_ratios, size=sample_size, replace=False)
            )
        else:
            normality_p = float("nan")
    else:
        se = ci_lower = ci_upper = p_value = p_value_pct = normality_p = float("nan")

    return {
        "excess_mass_ratio": excess_mass_ratio,
        "excess_count": excess,
        "observed_bunching": int(observed_bunching),
        "expected_bunching": expected_bunching,
        "se": se,
        "ci_lower": ci_lower,
        "ci_upper": ci_upper,
        "p_value": p_value,
        "p_value_percentile": p_value_pct,
        "bootstrap_normality_p": float(normality_p),
        "n_window": len(windowed),
        "threshold": threshold,
        "window_pct": window_pct,
        "poly_degree": poly_degree,
        "bootstrap_method": bootstrap_method,
        "bins": bin_centers,
        "observed_counts": counts,
        "counterfactual_counts": counterfactual,
        "excluded_mask": excluded_mask,
    }


def _bootstrap(
    windowed: np.ndarray,
    bin_edges: np.ndarray,
    bin_centers: np.ndarray,
    included_mask: np.ndarray,
    excluded_mask: np.ndarray,
    poly_degree: int,
    n_bootstrap: int,
    rng: np.random.Generator,
    method: str,
    observed_counts: np.ndarray,
    counterfactual: np.ndarray,
) -> np.ndarray:
    """Bootstrap fuer Standardfehler der Excess Mass.

    Zwei Methoden:
    - "residual" (Kleven/Waseem 2013): Residuen des Polynom-Fits resampled
    - "nonparametric": Rohdaten resampled, neues Histogramm + Fit
    """
    bootstrap_ratios = []

    if method == "residual":
        # Residuen = beobachtet - kontrafaktisch (nur auf included Bins)
        residuals = observed_counts[included_mask].astype(float) - counterfactual[included_mask]

        for _ in range(n_bootstrap):
            # Residuen resampled + auf kontrafaktische Werte addiert
            resampled_residuals = rng.choice(residuals, size=len(residuals), replace=True)
            synthetic_counts = observed_counts.copy().astype(float)
            synthetic_counts[included_mask] = counterfactual[included_mask] + resampled_residuals
            synthetic_counts = np.maximum(synthetic_counts, 0)

            # Neuer Fit auf synthetische Daten
            cf = _apply_integration_constraint(
                bin_centers, synthetic_counts, included_mask, excluded_mask, poly_degree
            )
            expected = cf[excluded_mask].sum()
            if expected > 0:
                excess = synthetic_counts[excluded_mask].sum() - expected
                bootstrap_ratios.append(excess / expected)

    else:  # nonparametric
        for _ in range(n_bootstrap):
            sample = rng.choice(windowed, size=len(windowed), replace=True)
            boot_counts, _ = np.histogram(sample, bins=bin_edges)

            if included_mask.sum() >= poly_degree + 1:
                cf = _apply_integration_constraint(
                    bin_centers, boot_counts, included_mask, excluded_mask, poly_degree
                )
                expected = cf[excluded_mask].sum()
                if expected > 0:
                    excess = boot_counts[excluded_mask].sum() - expected
                    bootstrap_ratios.append(excess / expected)

    return np.array(bootstrap_ratios)


def scaled_bunching_params(
    window_pct: float,
    base_window: float = 0.30,
    base_bunching_lower: float = -0.10,
    base_bunching_upper: float = 0.05,
    base_poly_degree: int = 7,
) -> dict:
    """Skaliert Bunching-Parameter proportional zum Analysefenster.

    Bei engeren Fenstern wird der Bunching-Bereich proportional verkleinert
    und der Polynomgrad reduziert, um genug Bins fuer den Fit zu haben.

    Args:
        window_pct: Gewuenschte Fenstergroesse (z.B. 0.10 fuer +-10%)

    Returns:
        Dict mit bunching_lower_pct, bunching_upper_pct, poly_degree
    """
    scale = window_pct / base_window
    poly_degree = max(3, int(base_poly_degree * scale))

    return {
        "bunching_lower_pct": base_bunching_lower * scale,
        "bunching_upper_pct": base_bunching_upper * scale,
        "poly_degree": poly_degree,
        "window_pct": window_pct,
    }
