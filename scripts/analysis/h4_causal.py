"""H4 Kausale Vertiefung: Bietergemeinschaften und Wettbewerbsintensitaet.

Coarsened Exact Matching (CEM) und Propensity Score Matching (PSM)
zur Identifikation kausaler Effekte von Bietergemeinschaften
auf die Wettbewerbsintensitaet (NUMBER_OFFERS).
"""

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import NearestNeighbors


def prepare_matching_data(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
) -> pd.DataFrame:
    """Merged scores + meta, erstellt Treatment + Kontrollvariablen.

    - is_group: B_AWARDED_TO_A_GROUP == "Y"
    - log_value: np.log1p(VALUE_EURO)
    - cpv_div: CPV[:5]
    - nuts2: TAL_LOCATION_NUTS[:3]
    - Dropna auf Treatment + Outcome (NUMBER_OFFERS)
    - Filtert auf TOP_TYPE in ["OPE", "RES"]
    """
    df = scores.merge(meta, on="ID_NOTICE_CAN", how="inner")

    # Filter: nur offene und nichtoffene Verfahren (kompetitiv)
    df = df[df["TOP_TYPE"].isin(["OPE", "RES"])].copy()

    if len(df) == 0:
        return df

    # Treatment-Variable
    df["is_group"] = df["B_AWARDED_TO_A_GROUP"] == "Y"

    # Kontrollvariablen
    df["log_value"] = np.log1p(df["VALUE_EURO"].astype(float))
    df["cpv_div"] = df["CPV"].astype(str).str[:5]
    df["nuts2"] = df["TAL_LOCATION_NUTS"].astype(str).str[:3]

    # Dropna auf Treatment + Outcome
    df = df.dropna(subset=["is_group", "NUMBER_OFFERS", "B_AWARDED_TO_A_GROUP"])

    return df.reset_index(drop=True)


def coarsen_variables(
    df: pd.DataFrame,
    value_bins: int = 4,
    year_bins: list[tuple] | None = None,
) -> pd.DataFrame:
    """Coarsened Exact Matching Variablen.

    - log_value → pd.qcut in value_bins Quartile
    - cpv_div, TOP_TYPE, nuts2, YEAR, CAE_TYPE, B_FRA_AGREEMENT: exakt
    - cem_stratum = String-Konkat aller coarsened Variablen
    """
    result = df.copy()

    # Auftragsvolumen in Quartile
    result["value_bin"] = pd.qcut(
        result["log_value"], q=value_bins, labels=False, duplicates="drop"
    ).astype(str)

    # Exakte Matching-Variablen als Strings
    exact_cols = ["cpv_div", "TOP_TYPE", "nuts2", "YEAR", "CAE_TYPE", "B_FRA_AGREEMENT"]
    str_parts = [result["value_bin"]]
    for col in exact_cols:
        if col in result.columns:
            str_parts.append(result[col].astype(str))

    # CEM-Stratum = Konkat aller Variablen
    result["cem_stratum"] = str_parts[0]
    for part in str_parts[1:]:
        result["cem_stratum"] = result["cem_stratum"] + "|" + part

    return result


def compute_cem_ate(
    df: pd.DataFrame,
    outcome_col: str = "NUMBER_OFFERS",
    treatment_col: str = "is_group",
    stratum_col: str = "cem_stratum",
) -> dict:
    """CEM-basierter Average Treatment Effect.

    - Gruppiert nach cem_stratum
    - Behaelt nur Strata mit Treatment UND Control
    - Pro Stratum: Mean-Differenz (Treatment - Control)
    - ATE = gewichteter Durchschnitt (Gewicht = Stratum-n)
    - ATT = gewichtet nur nach Treatment-n pro Stratum

    Returns: dict mit ate, att, n_matched, n_dropped, n_strata, per_stratum
    """
    # Strata mit Treatment UND Control identifizieren
    per_stratum = []
    grouped = df.groupby(stratum_col)

    for stratum_name, group in grouped:
        treated = group[group[treatment_col]]
        control = group[~group[treatment_col]]

        if len(treated) == 0 or len(control) == 0:
            continue

        mean_diff = treated[outcome_col].mean() - control[outcome_col].mean()
        n_t = len(treated)
        n_c = len(control)
        per_stratum.append(
            {
                "stratum": stratum_name,
                "n_treated": n_t,
                "n_control": n_c,
                "mean_diff": mean_diff,
            }
        )

    if not per_stratum:
        return {
            "ate": np.nan,
            "att": np.nan,
            "n_matched": 0,
            "n_dropped": len(df),
            "n_strata": 0,
            "per_stratum": [],
        }

    # ATE: gewichtet nach Gesamt-n pro Stratum
    total_n = sum(s["n_treated"] + s["n_control"] for s in per_stratum)
    ate = sum(
        s["mean_diff"] * (s["n_treated"] + s["n_control"]) / total_n
        for s in per_stratum
    )

    # ATT: gewichtet nach Treatment-n pro Stratum
    total_t = sum(s["n_treated"] for s in per_stratum)
    att = sum(s["mean_diff"] * s["n_treated"] / total_t for s in per_stratum)

    n_matched = sum(s["n_treated"] + s["n_control"] for s in per_stratum)

    return {
        "ate": ate,
        "att": att,
        "n_matched": n_matched,
        "n_dropped": len(df) - n_matched,
        "n_strata": len(per_stratum),
        "per_stratum": per_stratum,
    }


def _compute_smd(
    treated_vals: pd.Series,
    control_vals: pd.Series,
) -> float:
    """Standardized Mean Difference berechnen."""
    mean_t = treated_vals.mean()
    mean_c = control_vals.mean()
    std_t = treated_vals.std()
    std_c = control_vals.std()

    # Pooled standard deviation
    pooled_std = np.sqrt((std_t**2 + std_c**2) / 2)
    if pooled_std == 0:
        return 0.0
    return (mean_t - mean_c) / pooled_std


def check_confounder_balance(
    df: pd.DataFrame,
    matched_df: pd.DataFrame,
    covariates: list[str],
    treatment_col: str = "is_group",
) -> pd.DataFrame:
    """Standardized Mean Difference vor und nach Matching.

    SMD = (mean_treatment - mean_control) / pooled_std
    SMD < 0.1 = gut, 0.1-0.25 = akzeptabel, >0.25 = schlecht

    Returns: DataFrame mit covariate, smd_before, smd_after, balanced
    """
    rows = []
    for cov in covariates:
        # Numerische Konversion (fuer kategoriale Variablen)
        before_vals = pd.to_numeric(df[cov], errors="coerce")
        after_vals = pd.to_numeric(matched_df[cov], errors="coerce")

        # SMD vor Matching
        treated_before = before_vals[df[treatment_col]]
        control_before = before_vals[~df[treatment_col]]
        smd_before = _compute_smd(treated_before.dropna(), control_before.dropna())

        # SMD nach Matching (nur gematchte Strata)
        treated_after = after_vals[matched_df[treatment_col]]
        control_after = after_vals[~matched_df[treatment_col]]
        smd_after = _compute_smd(treated_after.dropna(), control_after.dropna())

        rows.append(
            {
                "covariate": cov,
                "smd_before": smd_before,
                "smd_after": smd_after,
                "balanced": abs(smd_after) < 0.25,
            }
        )

    return pd.DataFrame(rows)


def run_stratified_analysis(
    df: pd.DataFrame,
    strat_cols: list[str] | None = None,
    outcome_col: str = "NUMBER_OFFERS",
    treatment_col: str = "is_group",
    min_stratum_size: int = 10,
) -> pd.DataFrame:
    """Stratifizierte Analyse als CEM-Fallback.

    - Default-Strata: cpv_div x value_quartile
    - Pro Stratum: Mean-Diff, Mann-Whitney p
    - Bonferroni-Korrektur

    Returns: DataFrame mit stratum, n_treated, n_control, mean_diff, p_value, p_corrected
    """
    if len(df) == 0:
        return pd.DataFrame(
            columns=["stratum", "n_treated", "n_control", "mean_diff", "p_value", "p_corrected"]
        )

    if strat_cols is None:
        strat_cols = ["cpv_div"]
        # Value-Quartile erstellen falls nicht vorhanden
        if "value_quartile" not in df.columns and "log_value" in df.columns:
            df = df.copy()
            df["value_quartile"] = pd.qcut(
                df["log_value"], q=4, labels=False, duplicates="drop"
            )
            strat_cols.append("value_quartile")

    # Stratum-Schluessel zusammenbauen
    available_cols = [c for c in strat_cols if c in df.columns]
    if not available_cols:
        return pd.DataFrame(
            columns=["stratum", "n_treated", "n_control", "mean_diff", "p_value", "p_corrected"]
        )

    rows = []
    grouped = df.groupby(available_cols)

    for stratum_key, group in grouped:
        treated = group[group[treatment_col]]
        control = group[~group[treatment_col]]

        n_t = len(treated)
        n_c = len(control)

        # Mindestgroesse pruefen
        if n_t + n_c < min_stratum_size or n_t == 0 or n_c == 0:
            continue

        mean_diff = treated[outcome_col].mean() - control[outcome_col].mean()

        # Mann-Whitney U-Test
        try:
            _, p_val = stats.mannwhitneyu(
                treated[outcome_col], control[outcome_col], alternative="two-sided"
            )
        except ValueError:
            p_val = np.nan

        stratum_label = str(stratum_key) if isinstance(stratum_key, tuple) else str(stratum_key)
        rows.append(
            {
                "stratum": stratum_label,
                "n_treated": n_t,
                "n_control": n_c,
                "mean_diff": mean_diff,
                "p_value": p_val,
            }
        )

    if not rows:
        return pd.DataFrame(
            columns=["stratum", "n_treated", "n_control", "mean_diff", "p_value", "p_corrected"]
        )

    result = pd.DataFrame(rows)

    # Bonferroni-Korrektur
    n_tests = len(result)
    result["p_corrected"] = np.minimum(result["p_value"] * n_tests, 1.0)

    return result


def compute_effect_with_ci(
    df: pd.DataFrame,
    outcome_col: str = "NUMBER_OFFERS",
    treatment_col: str = "is_group",
    stratum_col: str = "cem_stratum",
    n_bootstrap: int = 1000,
    seed: int = 42,
) -> dict:
    """Bootstrap-CI und Cohen's d fuer CEM-ATE.

    Returns: dict mit ate, ci_lower, ci_upper, cohens_d, n_matched
    """
    # Punkt-Schaetzung
    base_result = compute_cem_ate(df, outcome_col, treatment_col, stratum_col)
    ate = base_result["ate"]
    n_matched = base_result["n_matched"]

    if n_matched == 0:
        return {
            "ate": np.nan,
            "ci_lower": np.nan,
            "ci_upper": np.nan,
            "cohens_d": np.nan,
            "n_matched": 0,
        }

    # Bootstrap-CI: Resampling innerhalb jedes Stratums
    rng = np.random.default_rng(seed)
    bootstrap_ates = []

    for _ in range(n_bootstrap):
        # Stratifiziertes Resampling
        boot_dfs = []
        for _, group in df.groupby(stratum_col):
            boot_sample = group.sample(n=len(group), replace=True, random_state=rng.integers(0, 2**31))
            boot_dfs.append(boot_sample)

        boot_df = pd.concat(boot_dfs, ignore_index=True)
        boot_result = compute_cem_ate(boot_df, outcome_col, treatment_col, stratum_col)
        if not np.isnan(boot_result["ate"]):
            bootstrap_ates.append(boot_result["ate"])

    bootstrap_ates = np.array(bootstrap_ates)
    ci_lower = float(np.percentile(bootstrap_ates, 2.5))
    ci_upper = float(np.percentile(bootstrap_ates, 97.5))

    # Cohen's d: ATE / pooled std des Outcomes
    treated_vals = df[df[treatment_col]][outcome_col]
    control_vals = df[~df[treatment_col]][outcome_col]
    pooled_std = np.sqrt(
        (treated_vals.std() ** 2 + control_vals.std() ** 2) / 2
    )
    cohens_d = ate / pooled_std if pooled_std > 0 else 0.0

    return {
        "ate": ate,
        "ci_lower": ci_lower,
        "ci_upper": ci_upper,
        "cohens_d": cohens_d,
        "n_matched": n_matched,
    }


def compute_psm_ate(
    df: pd.DataFrame,
    covariates: list[str] | None = None,
    caliper: float = 0.2,
    outcome_col: str = "NUMBER_OFFERS",
    treatment_col: str = "is_group",
    seed: int = 42,
) -> dict:
    """Propensity Score Matching via LogisticRegression + Nearest-Neighbor.

    1:1 Matching ohne Replacement. Caliper = caliper * std(PS).

    Returns: ate, n_matched, n_total, match_rate, cohens_d,
             ps_treated_mean, ps_control_mean, common_support
    """
    if covariates is None:
        covariates = ["log_value", "YEAR"]
        # Kategoriale Variablen als Dummies
        cat_cols = ["cpv_div", "TOP_TYPE", "nuts2", "CAE_TYPE"]
        covariates += [c for c in cat_cols if c in df.columns]

    # Feature-Matrix: numerische + Dummies fuer kategoriale
    num_cols = [c for c in covariates if df[c].dtype in [np.float64, np.int64, float, int]]
    cat_cols = [c for c in covariates if c not in num_cols]

    X_parts = [df[num_cols].copy()] if num_cols else []
    for col in cat_cols:
        dummies = pd.get_dummies(df[col], prefix=col, drop_first=True)
        X_parts.append(dummies)

    X = pd.concat(X_parts, axis=1).fillna(0).values
    y = df[treatment_col].values.astype(int)

    # Propensity Scores
    model = LogisticRegression(max_iter=1000, random_state=seed, solver="lbfgs")
    model.fit(X, y)
    ps = model.predict_proba(X)[:, 1]

    # Common Support
    treated_mask = df[treatment_col].values
    ps_t = ps[treated_mask]
    ps_c = ps[~treated_mask]
    cs_min = max(ps_t.min(), ps_c.min())
    cs_max = min(ps_t.max(), ps_c.max())

    # Caliper in PS-Einheiten
    caliper_abs = caliper * ps.std()

    # 1:1 Nearest-Neighbor-Matching (Treatment → Control)
    treated_idx = np.where(treated_mask)[0]
    control_idx = np.where(~treated_mask)[0]

    # Nur Common Support
    treated_in_cs = treated_idx[(ps[treated_idx] >= cs_min) & (ps[treated_idx] <= cs_max)]
    control_in_cs = control_idx[(ps[control_idx] >= cs_min) & (ps[control_idx] <= cs_max)]

    if len(treated_in_cs) == 0 or len(control_in_cs) == 0:
        return {
            "ate": np.nan, "n_matched": 0, "n_total": len(df),
            "match_rate": 0.0, "cohens_d": np.nan,
            "ps_treated_mean": float(ps_t.mean()), "ps_control_mean": float(ps_c.mean()),
            "common_support": (float(cs_min), float(cs_max)),
        }

    # Nearest Neighbor
    nn = NearestNeighbors(n_neighbors=1, metric="euclidean")
    nn.fit(ps[control_in_cs].reshape(-1, 1))
    distances, indices = nn.kneighbors(ps[treated_in_cs].reshape(-1, 1))

    # Caliper-Filter + ohne Replacement
    matched_t = []
    matched_c = []
    used_controls = set()
    for i, (dist, idx) in enumerate(zip(distances.ravel(), indices.ravel())):
        ctrl = control_in_cs[idx]
        if dist <= caliper_abs and ctrl not in used_controls:
            matched_t.append(treated_in_cs[i])
            matched_c.append(ctrl)
            used_controls.add(ctrl)

    n_matched = len(matched_t) * 2
    if n_matched == 0:
        return {
            "ate": np.nan, "n_matched": 0, "n_total": len(df),
            "match_rate": 0.0, "cohens_d": np.nan,
            "ps_treated_mean": float(ps_t.mean()), "ps_control_mean": float(ps_c.mean()),
            "common_support": (float(cs_min), float(cs_max)),
        }

    # ATE auf gematchten Paaren
    outcome = df[outcome_col].values
    y_t = outcome[matched_t]
    y_c = outcome[matched_c]
    ate = float(y_t.mean() - y_c.mean())

    # Cohen's d
    pooled_std = np.sqrt((y_t.std() ** 2 + y_c.std() ** 2) / 2)
    cohens_d = ate / pooled_std if pooled_std > 0 else 0.0

    return {
        "ate": ate,
        "n_matched": n_matched,
        "n_total": len(df),
        "match_rate": n_matched / len(df),
        "cohens_d": float(cohens_d),
        "ps_treated_mean": float(ps_t.mean()),
        "ps_control_mean": float(ps_c.mean()),
        "common_support": (float(cs_min), float(cs_max)),
    }


def compute_subgroup_effects(
    df: pd.DataFrame,
    n_quartiles: int = 4,
    outcome_col: str = "NUMBER_OFFERS",
    treatment_col: str = "is_group",
    min_n: int = 5,
) -> pd.DataFrame:
    """H4-Effekt nach VALUE_EURO-Quartil.

    Filtert Platzhalter (VALUE_EURO >= 100). Pro Quartil: Mann-Whitney + Cohen's d.
    Bonferroni ueber n_quartiles.

    Returns: quartile, range_min, range_max, n_treated, n_control,
             mean_diff, cohens_d, p_value, p_corrected
    """
    # Platzhalter filtern
    filtered = df[df["VALUE_EURO"] >= 100].copy() if "VALUE_EURO" in df.columns else df.copy()

    if len(filtered) < n_quartiles:
        return pd.DataFrame(columns=[
            "quartile", "range_min", "range_max", "n_treated", "n_control",
            "mean_diff", "cohens_d", "p_value", "p_corrected",
        ])

    # Quartile erstellen
    filtered["_quartile"] = pd.qcut(
        filtered["VALUE_EURO"], q=n_quartiles, labels=False, duplicates="drop"
    )

    rows = []
    for q, group in filtered.groupby("_quartile"):
        treated = group[group[treatment_col]]
        control = group[~group[treatment_col]]

        if len(treated) < min_n or len(control) < min_n:
            rows.append({
                "quartile": int(q),
                "range_min": float(group["VALUE_EURO"].min()),
                "range_max": float(group["VALUE_EURO"].max()),
                "n_treated": len(treated), "n_control": len(control),
                "mean_diff": np.nan, "cohens_d": np.nan,
                "p_value": np.nan, "p_corrected": np.nan,
            })
            continue

        mean_diff = treated[outcome_col].mean() - control[outcome_col].mean()

        try:
            _, p_val = stats.mannwhitneyu(
                treated[outcome_col], control[outcome_col], alternative="two-sided"
            )
        except ValueError:
            p_val = np.nan

        pooled_std = np.sqrt(
            (treated[outcome_col].std() ** 2 + control[outcome_col].std() ** 2) / 2
        )
        d = mean_diff / pooled_std if pooled_std > 0 else 0.0

        rows.append({
            "quartile": int(q),
            "range_min": float(group["VALUE_EURO"].min()),
            "range_max": float(group["VALUE_EURO"].max()),
            "n_treated": len(treated), "n_control": len(control),
            "mean_diff": float(mean_diff), "cohens_d": float(d),
            "p_value": float(p_val) if not np.isnan(p_val) else np.nan,
            "p_corrected": np.nan,
        })

    result = pd.DataFrame(rows)
    # Bonferroni
    n_tests = result["p_value"].notna().sum()
    if n_tests > 0:
        result["p_corrected"] = np.where(
            result["p_value"].notna(),
            np.minimum(result["p_value"] * n_tests, 1.0),
            np.nan,
        )
    return result


def compare_matching_methods(
    df: pd.DataFrame,
    outcome_col: str = "NUMBER_OFFERS",
    treatment_col: str = "is_group",
) -> pd.DataFrame:
    """Vergleicht Naive, CEM, PSM Schaetzungen.

    Returns: DataFrame mit method, ate, n_matched, match_rate, cohens_d
    """
    rows = []

    # Naiv
    treated = df[df[treatment_col]][outcome_col]
    control = df[~df[treatment_col]][outcome_col]
    naive_ate = float(treated.mean() - control.mean())
    pooled = np.sqrt((treated.std() ** 2 + control.std() ** 2) / 2)
    naive_d = naive_ate / pooled if pooled > 0 else 0.0
    rows.append({
        "method": "naive",
        "ate": naive_ate,
        "n_matched": len(df),
        "match_rate": 1.0,
        "cohens_d": float(naive_d),
    })

    # CEM
    cem_df = coarsen_variables(df)
    cem_result = compute_cem_ate(cem_df, outcome_col, treatment_col)
    cem_d = _compute_smd(
        cem_df[cem_df[treatment_col]][outcome_col],
        cem_df[~cem_df[treatment_col]][outcome_col],
    ) if cem_result["n_matched"] > 0 else np.nan
    rows.append({
        "method": "cem",
        "ate": cem_result["ate"],
        "n_matched": cem_result["n_matched"],
        "match_rate": cem_result["n_matched"] / len(df) if len(df) > 0 else 0.0,
        "cohens_d": float(cem_d),
    })

    # PSM
    psm_result = compute_psm_ate(df, outcome_col=outcome_col, treatment_col=treatment_col)
    rows.append({
        "method": "psm",
        "ate": psm_result["ate"],
        "n_matched": psm_result["n_matched"],
        "match_rate": psm_result["match_rate"],
        "cohens_d": psm_result["cohens_d"],
    })

    return pd.DataFrame(rows)
