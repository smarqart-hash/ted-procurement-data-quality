"""Lieferanten-Platzhalter-Analyse: Ueberpraesentierung von VALUE_EURO-Artefakten pro Supplier.

Prueft ob einzelne Supplier systematisch haeufiger Platzhalter-Werte aufweisen
als die Grundrate erwarten laesst — als Hinweis auf moegliche Datenartefakte
oder Meldepraktiken bestimmter Vergabestellen.
"""
# pytest soll dieses Modul nicht als Test-Datei interpretieren
__test__ = False

import numpy as np
import pandas as pd
from scipy import stats


def compute_supplier_placeholder_rates(
    df: pd.DataFrame,
    threshold: float = 100,
    min_wins: int = 5,
    supplier_col: str = "WIN_NAME",
) -> pd.DataFrame:
    """Berechnet Platzhalter-Rate pro Supplier.

    Args:
        df: DataFrame mit VALUE_EURO, supplier_col, CAE_NAME
        threshold: Schwellenwert in EUR (Werte darunter = Platzhalter)
        min_wins: Minimale Anzahl Auftraege fuer Aufnahme
        supplier_col: Spaltenname fuer Supplier-Identifikation

    Returns:
        DataFrame(supplier, n_wins, n_ph_wins, ph_win_rate, n_distinct_buyers),
        absteigend nach ph_win_rate sortiert

    Hinweis: Fuer konsistente Ergebnisse mit Entity Resolution empfohlen,
    supplier_col="WIN_NAME_RESOLVED" zu verwenden, nachdem apply_entity_mapping()
    aus deepdive.py angewendet wurde.
    """
    # Platzhalter-Flag pro Record
    ph_mask = df["VALUE_EURO"] < threshold

    # Aggregation pro Supplier
    grouped = df.groupby(supplier_col)

    n_wins = grouped.size().rename("n_wins")
    n_ph_wins = ph_mask.groupby(df[supplier_col]).sum().astype(int).rename("n_ph_wins")
    n_distinct_buyers = grouped["CAE_NAME"].nunique().rename("n_distinct_buyers")

    result = pd.concat([n_wins, n_ph_wins, n_distinct_buyers], axis=1)
    result = result.reset_index().rename(columns={supplier_col: "supplier"})

    # Platzhalter-Rate berechnen
    result["ph_win_rate"] = result["n_ph_wins"] / result["n_wins"]

    # Mindest-Auftraege filtern
    result = result[result["n_wins"] >= min_wins].copy()

    # Absteigend nach ph_win_rate sortieren
    result = result.sort_values("ph_win_rate", ascending=False).reset_index(drop=True)

    return result[["supplier", "n_wins", "n_ph_wins", "ph_win_rate", "n_distinct_buyers"]]


def test_supplier_placeholder_independence(
    df: pd.DataFrame,
    threshold: float = 100,
    min_wins: int = 5,
    supplier_col: str = "WIN_NAME",
) -> dict:
    """Chi2-Unabhaengigkeitstest: Sind PH-Raten gleichmaessig ueber Supplier verteilt?

    ACHTUNG: Signifikanz kann durch Buyer-Clustering getrieben sein (Supplier
    gewinnt bei PH-lastigen Vergabestellen). n_distinct_buyers in supplier_rates
    erlaubt Post-hoc-Filterung auf Supplier mit >= 3 verschiedenen Buyern.

    Args:
        df: DataFrame mit VALUE_EURO, supplier_col
        threshold: Schwellenwert in EUR
        min_wins: Minimale Auftraege pro Supplier
        supplier_col: Spaltenname fuer Supplier

    Returns:
        dict(chi2, p_value, dof, n_suppliers_tested, cramers_v, n_records_tested)
    """
    # Platzhalter-Flag
    df_work = df[[supplier_col, "VALUE_EURO"]].copy()
    df_work["is_ph"] = (df_work["VALUE_EURO"] < threshold).astype(int)

    # Nur Supplier mit min_wins
    win_counts = df_work.groupby(supplier_col).size()
    valid_suppliers = win_counts[win_counts >= min_wins].index
    df_filtered = df_work[df_work[supplier_col].isin(valid_suppliers)]

    # Kontingenztabelle: Supplier x PH-Status
    contingency = pd.crosstab(df_filtered[supplier_col], df_filtered["is_ph"])

    # Sicherstellen dass beide Spalten (0 und 1) vorhanden
    for col in [0, 1]:
        if col not in contingency.columns:
            contingency[col] = 0

    n = len(df_filtered)
    n_suppliers_found = int(len(valid_suppliers))

    # Keine auswertbaren Daten -> leeres Ergebnis zurueckgeben
    if n == 0 or n_suppliers_found < 2 or contingency.shape[0] < 2:
        return {
            "chi2": float("nan"),
            "p_value": float("nan"),
            "dof": 0,
            "n_suppliers_tested": n_suppliers_found,
            "cramers_v": float("nan"),
            "n_records_tested": n,
        }

    chi2_stat, p_value, dof, _ = stats.chi2_contingency(contingency[[0, 1]])

    min_dim = min(contingency.shape) - 1
    # Cramers V absichern gegen Division durch Null
    if n == 0 or min_dim <= 0:
        cramers_v = 0.0
    else:
        cramers_v = float(np.sqrt(chi2_stat / (n * min_dim)))

    return {
        "chi2": float(chi2_stat),
        "p_value": float(p_value),
        "dof": int(dof),
        "n_suppliers_tested": n_suppliers_found,
        "cramers_v": cramers_v,
        "n_records_tested": n,
    }


# pytest soll diese Funktion nicht als Test-Fixture interpretieren
test_supplier_placeholder_independence.__test__ = False  # type: ignore[attr-defined]


def test_supplier_individual_overrepresentation(
    supplier_rates: pd.DataFrame,
    baseline_rate: float,
    alpha: float = 0.05,
) -> pd.DataFrame:
    """Binomialtest je Supplier: Ist PH-Rate signifikant hoeher als Baseline?

    Verwendet scipy.stats.binomtest (one-sided "greater") mit Bonferroni-Korrektur
    fuer multiple Vergleiche.

    Args:
        supplier_rates: Ausgabe von compute_supplier_placeholder_rates()
        baseline_rate: Erwartete PH-Rate in der Grundgesamtheit
        alpha: Signifikanzniveau (nach Bonferroni-Korrektur)

    Returns:
        DataFrame(supplier, n_wins, n_ph_wins, ph_win_rate, p_value, p_bonferroni, significant),
        aufsteigend nach p_bonferroni sortiert
    """
    n_suppliers = len(supplier_rates)
    rows = []

    for _, row in supplier_rates.iterrows():
        n_wins = int(row["n_wins"])
        n_ph = int(row["n_ph_wins"])

        # Binomialtest: einseitig (Ueberrepraesentierung)
        binom_result = stats.binomtest(n_ph, n_wins, baseline_rate, alternative="greater")
        p_val = float(binom_result.pvalue)

        # Bonferroni-Korrektur
        p_bonf = min(p_val * n_suppliers, 1.0)

        rows.append({
            "supplier": row["supplier"],
            "n_wins": n_wins,
            "n_ph_wins": n_ph,
            "ph_win_rate": float(row["ph_win_rate"]),
            "p_value": p_val,
            "p_bonferroni": p_bonf,
            "significant": p_bonf < alpha,
        })

    result = pd.DataFrame(rows)
    if len(result) == 0:
        return result

    return result.sort_values("p_bonferroni", ascending=True).reset_index(drop=True)


# pytest soll diese Funktion nicht als Test-Fixture interpretieren
test_supplier_individual_overrepresentation.__test__ = False  # type: ignore[attr-defined]


def correlate_supplier_ph_with_integrity(
    supplier_rates: pd.DataFrame,
    scores_df: pd.DataFrame,
    meta_df: pd.DataFrame,
    supplier_col: str = "WIN_NAME",
) -> dict:
    """Spearman-Korrelation zwischen Supplier-PH-Rate und mittlerem Integrity-Index.

    Merged scores_df ueber ID_NOTICE_CAN mit meta_df (die supplier_col enthaelt),
    berechnet mittleren integrity_index pro Supplier und korreliert mit ph_win_rate.
    Nur Supplier die in beiden DataFrames vorkommen werden beruecksichtigt.

    Args:
        supplier_rates: Ausgabe von compute_supplier_placeholder_rates()
        scores_df: DataFrame mit ID_NOTICE_CAN, integrity_index
        meta_df: DataFrame mit ID_NOTICE_CAN, supplier_col
        supplier_col: Spaltenname fuer Supplier in meta_df

    Returns:
        dict(spearman_rho, p_value, n_suppliers, mean_ph_rate, mean_integrity)
    """
    # Scores mit Metadaten verbinden
    merged = scores_df[["ID_NOTICE_CAN", "integrity_index"]].merge(
        meta_df[["ID_NOTICE_CAN", supplier_col]],
        on="ID_NOTICE_CAN",
        how="inner",
    )

    # Mittleren Integrity-Index pro Supplier
    mean_integrity = (
        merged.groupby(supplier_col)["integrity_index"]
        .mean()
        .reset_index()
        .rename(columns={supplier_col: "supplier", "integrity_index": "mean_integrity_index"})
    )

    # Mit supplier_rates verbinden (nur gemeinsame Supplier)
    combined = supplier_rates[["supplier", "ph_win_rate"]].merge(
        mean_integrity,
        on="supplier",
        how="inner",
    ).dropna(subset=["ph_win_rate", "mean_integrity_index"])

    n_suppliers = len(combined)

    if n_suppliers < 3:
        # Zu wenige Datenpunkte fuer sinnvolle Korrelation
        return {
            "spearman_rho": float("nan"),
            "p_value": float("nan"),
            "n_suppliers": n_suppliers,
            "mean_ph_rate": float(combined["ph_win_rate"].mean()) if n_suppliers > 0 else float("nan"),
            "mean_integrity": float(combined["mean_integrity_index"].mean()) if n_suppliers > 0 else float("nan"),
        }

    rho, p_val = stats.spearmanr(combined["ph_win_rate"], combined["mean_integrity_index"])

    return {
        "spearman_rho": float(rho),
        "p_value": float(p_val),
        "n_suppliers": n_suppliers,
        "mean_ph_rate": float(combined["ph_win_rate"].mean()),
        "mean_integrity": float(combined["mean_integrity_index"].mean()),
    }
