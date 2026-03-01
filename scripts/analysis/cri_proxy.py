"""CRI-Proxy-Berechnung nach Fazekas/Kocsis 2020.

Berechnet einen vereinfachten Composite Risk Index (CRI) aus 4 Kern-Indikatoren
und analysiert, ob Platzhalter-Records (VALUE_EURO < threshold) systematisch
andere CRI-Werte aufweisen als regulaere Records.
"""
import numpy as np
import pandas as pd
from scipy import stats

from scripts.scoring.indicators import (
    compute_no_publication,
    compute_procedure_type,
    compute_short_deadline,
    compute_single_bidder,
)


def compute_cri_proxy(df: pd.DataFrame) -> pd.DataFrame:
    """Berechnet DIGIWHIST CRI-Proxy aus 4 Kern-Indikatoren.

    CRI-Komponenten nach Fazekas/Kocsis 2020:
    - cri_single_bidder: Einzelbieter (CPV-normalisiert)
    - cri_procedure_type: Verfahrenstyp (fester Score)
    - cri_no_call: Keine Bekanntmachung (binaer)
    - cri_decision_period: Kurze Vergabedauer (Z-Score)

    CRI-Composite = Gleichgewichteter Mean der nicht-NaN Indikatoren.
    CRI-Coverage = Anteil nicht-NaN Indikatoren / 4.

    WICHTIG: VALUE_EURO wird NICHT fuer den CRI verwendet.
    Die PH-Gruppierung erfolgt spaeter in compare_cri_by_placeholder_status().

    Args:
        df: TED-Datensatz mit Spalten NUMBER_OFFERS, TOP_TYPE,
            DT_DISPATCH, DT_AWARD, CPV, ID_NOTICE_CAN, ID_TYPE, VALUE_EURO.

    Returns:
        DataFrame mit ID_NOTICE_CAN und CRI-Komponenten.
    """
    # Einzelne Indikatoren berechnen (haengen NICHT von VALUE_EURO ab)
    single_bidder = compute_single_bidder(df)
    procedure_type = compute_procedure_type(df)
    no_call = compute_no_publication(df)
    decision_period = compute_short_deadline(df)

    # Indikatoren zusammenfuehren
    components = pd.DataFrame(
        {
            "cri_single_bidder": single_bidder,
            "cri_procedure_type": procedure_type,
            "cri_no_call": no_call,
            "cri_decision_period": decision_period,
        },
        index=df.index,
    )

    # Coverage: Anteil berechnbarer Indikatoren
    n_available = components.notna().sum(axis=1)
    cri_coverage = n_available / 4.0

    # Composite: Gleichgewichteter Mean ueber alle nicht-NaN Indikatoren
    cri_composite = components.mean(axis=1, skipna=True)
    # Wenn kein einziger Indikator berechenbar: NaN statt 0
    cri_composite = cri_composite.where(n_available > 0, other=np.nan)

    result = pd.DataFrame(
        {
            "ID_NOTICE_CAN": df["ID_NOTICE_CAN"],
            "cri_single_bidder": single_bidder.values,
            "cri_procedure_type": procedure_type.values,
            "cri_no_call": no_call.values,
            "cri_decision_period": decision_period.values,
            "cri_composite": cri_composite.values,
            "cri_coverage": cri_coverage.values,
        },
        index=df.index,
    )

    return result


def _cohens_d(group_a: pd.Series, group_b: pd.Series) -> float:
    """Berechnet Cohen's d als Effektstaerken-Mass.

    d = (mean_a - mean_b) / pooled_std
    pooled_std = sqrt(((n1-1)*s1^2 + (n2-1)*s2^2) / (n1+n2-2))

    Returns:
        Cohen's d (positiv wenn group_a > group_b).
    """
    a = group_a.dropna()
    b = group_b.dropna()
    n_a, n_b = len(a), len(b)

    if n_a < 2 or n_b < 2:
        return np.nan

    mean_diff = a.mean() - b.mean()
    # Gepoolte Standardabweichung
    pooled_var = ((n_a - 1) * a.var(ddof=1) + (n_b - 1) * b.var(ddof=1)) / (
        n_a + n_b - 2
    )
    pooled_std = np.sqrt(pooled_var)

    if pooled_std == 0:
        return 0.0

    return float(mean_diff / pooled_std)


def compare_cri_by_placeholder_status(
    df: pd.DataFrame, threshold: float = 100.0
) -> dict:
    """Vergleicht CRI-Verteilungen zwischen PH- und Non-PH-Records.

    Korrigierter Ansatz (Adversarial Review 2026-03-01):
    1. CRI auf GESAMTEM Datensatz berechnen (VALUE_EURO irrelevant)
    2. Split nach PH-Status (VALUE_EURO < threshold)
    3. Statistische Vergleiche zwischen den Gruppen

    Falls PH-Records systematisch hoehere CRI haben, verzerrt ihre Praesenz
    die Gesamt-CRI-Verteilung nach oben.

    Args:
        df: TED-Datensatz mit VALUE_EURO und CRI-relevanten Spalten.
        threshold: Schwellenwert in EUR fuer PH-Definition (Standard: 100).

    Returns:
        Dict mit Vergleichsstatistiken:
        - n_ph, n_non_ph: Gruppengroessen (Records mit berechenbarem CRI)
        - mean_cri_ph, mean_cri_non_ph: Mittelwerte
        - median_cri_ph, median_cri_non_ph: Mediane
        - cohens_d: Effektstaerke (positiv = PH hat hoehere CRI)
        - ks_statistic, ks_p_value: Kolmogorov-Smirnov-Test
        - ph_in_top_decile_pct: Anteil PH-Records im Top-10% aller Records
        - expected_top_decile_pct: Erwartungswert bei Gleichverteilung (10.0)
    """
    # Schritt 1: CRI fuer ALLE Records berechnen
    cri_df = compute_cri_proxy(df)

    # VALUE_EURO aus Original-DataFrame fuer Gruppierung
    merged = cri_df.copy()
    merged["VALUE_EURO"] = df["VALUE_EURO"].values

    # Nur Records mit berechenbarem CRI (composite nicht NaN)
    valid_mask = merged["cri_composite"].notna() & merged["VALUE_EURO"].notna()
    valid = merged[valid_mask]

    # Schritt 2: Split nach PH-Status
    ph_mask = valid["VALUE_EURO"] < threshold
    ph_group = valid.loc[ph_mask, "cri_composite"]
    non_ph_group = valid.loc[~ph_mask, "cri_composite"]

    # Schritt 3: Statistische Vergleiche
    if len(ph_group) == 0 or len(non_ph_group) == 0:
        return {
            "n_ph": len(ph_group),
            "n_non_ph": len(non_ph_group),
            "mean_cri_ph": np.nan,
            "mean_cri_non_ph": np.nan,
            "median_cri_ph": np.nan,
            "median_cri_non_ph": np.nan,
            "cohens_d": np.nan,
            "ks_statistic": np.nan,
            "ks_p_value": np.nan,
            "ph_in_top_decile_pct": np.nan,
            "expected_top_decile_pct": 10.0,
        }

    # KS-Test zwischen PH- und Non-PH-Gruppe
    ks_result = stats.ks_2samp(ph_group.values, non_ph_group.values)

    # Dezil-Analyse: Welcher Anteil der PH-Records liegt im Top-10% aller Records?
    top_decile_cutoff = valid["cri_composite"].quantile(0.9)
    n_ph_in_top = (ph_group >= top_decile_cutoff).sum()
    ph_in_top_decile_pct = float(n_ph_in_top / len(ph_group) * 100) if len(ph_group) > 0 else np.nan

    return {
        "n_ph": int(len(ph_group)),
        "n_non_ph": int(len(non_ph_group)),
        "mean_cri_ph": float(ph_group.mean()),
        "mean_cri_non_ph": float(non_ph_group.mean()),
        "median_cri_ph": float(ph_group.median()),
        "median_cri_non_ph": float(non_ph_group.median()),
        "cohens_d": _cohens_d(ph_group, non_ph_group),
        "ks_statistic": float(ks_result.statistic),
        "ks_p_value": float(ks_result.pvalue),
        "ph_in_top_decile_pct": ph_in_top_decile_pct,
        "expected_top_decile_pct": 10.0,
    }


def compare_cri_cross_country(country_dfs: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Berechnet CRI-Proxy fuer mehrere Laender und vergleicht.

    Fuer Deutschland (DE) wird zusaetzlich eine Zeile "DE_non_ph" erstellt,
    die nur Records mit VALUE_EURO >= 100 EUR beruecksichtigt.

    Args:
        country_dfs: Mapping von Laendercode zu DataFrame,
            z.B. {"DE": df_de, "FR": df_fr, "IT": df_it, "ES": df_es}.

    Returns:
        DataFrame mit Zeilen pro Land und Spalten:
        country, cri_mean, cri_median, cri_std, n_records, cri_coverage_mean.
    """
    rows = []

    for country, df in country_dfs.items():
        # CRI fuer alle Records des Landes
        cri_df = compute_cri_proxy(df)
        valid_cri = cri_df["cri_composite"].dropna()

        rows.append(
            {
                "country": country,
                "cri_mean": float(valid_cri.mean()) if len(valid_cri) > 0 else np.nan,
                "cri_median": float(valid_cri.median()) if len(valid_cri) > 0 else np.nan,
                "cri_std": float(valid_cri.std()) if len(valid_cri) > 0 else np.nan,
                "n_records": len(valid_cri),
                "cri_coverage_mean": float(cri_df["cri_coverage"].mean()),
            }
        )

        # Zusaetzliche DE-Zeile ohne Platzhalter (nur wenn VALUE_EURO vorhanden)
        if country == "DE" and "VALUE_EURO" in df.columns:
            non_ph_mask = df["VALUE_EURO"].notna() & (df["VALUE_EURO"] >= 100.0)
            df_non_ph = df[non_ph_mask].reset_index(drop=True)
            cri_non_ph = compute_cri_proxy(df_non_ph)
            valid_non_ph = cri_non_ph["cri_composite"].dropna()

            rows.append(
                {
                    "country": "DE_non_ph",
                    "cri_mean": float(valid_non_ph.mean()) if len(valid_non_ph) > 0 else np.nan,
                    "cri_median": float(valid_non_ph.median()) if len(valid_non_ph) > 0 else np.nan,
                    "cri_std": float(valid_non_ph.std()) if len(valid_non_ph) > 0 else np.nan,
                    "n_records": len(valid_non_ph),
                    "cri_coverage_mean": float(cri_non_ph["cri_coverage"].mean()),
                }
            )

    return pd.DataFrame(rows)
