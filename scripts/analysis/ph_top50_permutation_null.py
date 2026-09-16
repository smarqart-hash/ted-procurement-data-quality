"""B1.1b -- Selektionskorrigierter Permutationstest fuer B1.1 (revision analysis).

Einwand (interne Messungs-Review, Befunde 2 + 6): Die 46 Platzhalter-Records aus B1.1 wurden ueber
den 7er-Composite selektiert, der die fuenf Prozessindikatoren bereits enthaelt. Ihre hohe
Prozess-Retention im wertfreien 5er-Score (38/46 im Top-1%) ist deshalb zum Teil
Konditionierungseffekt; eine unkonditionierte Basisrate (0,46 von 46) ist der falsche
Vergleich. Gefordert ist eine Nullverteilung, die dieselbe Selektion wiederholt.

Nullhypothese H0: Der Wertkanal (ind_5, ind_6, Platzhalter-Status) traegt keine
Information ueber das Prozessprofil eines Records. Umsetzung: Das Tripel
(ind_5, ind_6, is_placeholder) wird als EINHEIT ueber Records permutiert, innerhalb von
Strata. Strata = Halbjahres-Kohorte (aus DT_DISPATCH, wie die Temporal-Baseline in
scripts/scoring/indicators.py) x CPV-Division (CPV[:5], wie die Z-Score-Gruppen von
ind_1/ind_2/ind_5) x Missingness-Muster der fuenf Prozessindikatoren (NaN-Bitmuster).
Strata mit < 2 Records bleiben unpermutiert (Anzahl wird berichtet).

Je Permutation: 7er-Composite = Mittel skipna neu bilden, Top-50 des Open-Procedure-
Universums mit der Paper-Methode selektieren (sort + head(50), ID-Tiebreak, identisch zu
top50_indicator_breakdown.select_top_n_open_procedure), darin die Records mit
(permutiertem) Platzhalter-Flag nehmen und ihre Prozess-Retention im FIXEN 5er-Score
messen (Anzahl im 5er-Top-50 / Top-500 / Top-1%, Median-Perzentil). Der 5er-Score und
seine Raenge werden einmal vorab berechnet (ph_top50_valuefree_rank) und nicht permutiert.

Zweite, schwaechere Null: globale Permutation ohne Strata (macht den Stratum-Effekt
sichtbar). Beobachteter Wert = Identitaets-Permutation durch dieselbe Pipeline; der Runner
prueft, dass diese die Paper-Top-50 (46/50 Platzhalter) exakt reproduziert.

Datenquelle wie B1.1: integrity_scores_v1.1.parquet + ted_cpv45_de_2018_2023_clean.parquet.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from scripts.analysis.ph_top50_valuefree_rank import (
    SCORE_5_COL,
    VALUEFREE_COLS,
    budget_thresholds,
    compute_valuefree_scores,
    rank_and_percentile,
)
from scripts.analysis.top50_indicator_breakdown import (
    INDICATOR_COLS,
    deduplicate_clean,
    is_placeholder,
    join_scores_with_metadata,
    select_top_n_open_procedure,
)
from scripts.scoring.indicators import assign_temporal_cohort

ID_COL = "ID_NOTICE_CAN"
IND5_COL = "ind_5_price_anomaly"
IND6_COL = "ind_6_contract_splitting"
PH_COL = "is_placeholder"
PROCESS_COLS = VALUEFREE_COLS  # ind_1, ind_2, ind_3, ind_4, ind_8 (fix, nicht permutiert)

# Permutierte Einheit: Wertkanal-Tripel.
VALUE_CHANNEL_COLS = (IND5_COL, IND6_COL, PH_COL)

# Stratum-Bausteine
COHORT_COL = "cohort"
CPV_DIV_COL = "cpv_div"
MISSING_PATTERN_COL = "missing_pattern"
STRATUM_COL = "stratum"
UNKNOWN_COHORT = "UNK"  # wie indicators.py: fehlendes Datum -> "UNK"
MIN_STRATUM_SIZE = 2  # kleiner -> unpermutiert

# Kenngroessen je Permutation (Reihenfolge = Spalten der Null-Matrix)
METRIC_KEYS = (
    "n_ph_in_top50",
    "n_in_5er_top50",
    "n_in_5er_top500",
    "n_in_5er_top1pct",
    "share_in_5er_top50",
    "share_in_5er_top500",
    "share_in_5er_top1pct",
    "median_pct_5er",
)
# Prozess-Retention im engeren Sinn (Interpretationslogik bezieht sich auf diese vier).
RETENTION_KEYS = ("n_in_5er_top50", "n_in_5er_top500", "n_in_5er_top1pct", "median_pct_5er")

DEFAULT_N_PERM = 1000
DEFAULT_SEED = 20260909
DEFAULT_N_TOP = 50


# --------------------------------------------------------------------------- #
# Datenaufbereitung                                                            #
# --------------------------------------------------------------------------- #


def derive_cohort(dt_dispatch: pd.Series) -> pd.Series:
    """Halbjahres-Kohorte (YYYY-H1/H2) aus DT_DISPATCH, identisch zur Scoring-Pipeline.

    indicators.py parst DT_DISPATCH mit dayfirst=True (Format dd/mm/yy) und faellt bei
    fehlendem Datum auf "UNK" zurueck. Hier wird exakt derselbe Pfad genutzt, damit die
    Strata mit den Z-Score-Kohorten von ind_1/ind_2/ind_5 uebereinstimmen.

    assign_temporal_cohort wird nur auf gueltige Daten angewandt: enthaelt der Vektor NaT,
    wird dt.year dort float und die Labels lauten "2019.0-H1" statt "2019-H1" (Artefakt der
    Pipeline-Funktion; auf den v1.1-Daten ohne Wirkung, weil DT_DISPATCH dort 0 NaN hat).
    """
    dt = pd.to_datetime(dt_dispatch, dayfirst=True, errors="coerce")
    cohorts = pd.Series(UNKNOWN_COHORT, index=dt.index, dtype=object)
    valid = dt.notna()
    if valid.any():
        cohorts.loc[valid] = assign_temporal_cohort(dt.loc[valid]).astype(str).to_numpy()
    return cohorts.astype(str)


def missingness_pattern(frame: pd.DataFrame, cols: list[str]) -> pd.Series:
    """NaN-Bitmuster ueber cols als String ('0' = vorhanden, '1' = NaN), Reihenfolge cols."""
    bits = frame[cols].isna().astype(int).astype(str)
    return bits.agg("".join, axis=1)


def attach_strata(ope: pd.DataFrame, clean: pd.DataFrame) -> pd.DataFrame:
    """Haengt Kohorte, CPV-Division, Missingness-Muster, Stratum-Label + PH-Flag an.

    CPV und DT_DISPATCH kommen aus dem deduplizierten clean-Datensatz (pro Notice
    konstant, verifiziert 2026-09-09). Fehlt eine Zuordnung, wird hart abgebrochen.

    Args:
        ope: Open-Procedure-Teilmenge (gejoint via join_scores_with_metadata)
        clean: TED-clean mit ID_NOTICE_CAN, CPV, DT_DISPATCH (Lot-Ebene, wird dedupliziert)

    Returns:
        Kopie von ope mit den Spalten cohort, cpv_div, missing_pattern, stratum, is_placeholder

    Raises:
        KeyError: fehlende Spalten
        ValueError: Records ohne CPV/DT_DISPATCH-Zuordnung
    """
    for col in ("CPV", "DT_DISPATCH", ID_COL):
        if col not in clean.columns:
            raise KeyError(f"clean fehlt Spalte {col}")
    missing = [c for c in INDICATOR_COLS + ["VALUE_EURO"] if c not in ope.columns]
    if missing:
        raise KeyError(f"ope fehlt Spalten {missing}")
    # Quelle fuer CPV/DT_DISPATCH ist ausschliesslich clean; ein ope mit diesen Spalten
    # wuerde beim Merge stille _x/_y-Suffixe erzeugen -> explizit abweisen.
    clashing = [c for c in ("CPV", "DT_DISPATCH") if c in ope.columns]
    if clashing:
        raise ValueError(f"ope traegt bereits {clashing}; Quelle ist clean")

    meta = deduplicate_clean(clean)[[ID_COL, "CPV", "DT_DISPATCH"]]
    out = ope.merge(meta, on=ID_COL, how="left")
    if len(out) != len(ope):
        raise ValueError("Merge mit CPV/DT_DISPATCH hat die Zeilenzahl veraendert")
    if out["CPV"].isna().any():
        raise ValueError(f"{int(out['CPV'].isna().sum())} Records ohne CPV nach Merge")

    out[COHORT_COL] = derive_cohort(out["DT_DISPATCH"])
    out[CPV_DIV_COL] = out["CPV"].astype(str).str[:5]
    out[MISSING_PATTERN_COL] = missingness_pattern(out, PROCESS_COLS)
    out[STRATUM_COL] = out[CPV_DIV_COL] + "|" + out[COHORT_COL] + "|" + out[MISSING_PATTERN_COL]
    out[PH_COL] = is_placeholder(out["VALUE_EURO"]).to_numpy()
    return out


def strata_summary(ope: pd.DataFrame) -> dict[str, object]:
    """Kennzahlen der Strata (Anzahl, Singletons, Bausteine) fuer den Report."""
    sizes = ope[STRATUM_COL].value_counts()
    small = sizes[sizes < MIN_STRATUM_SIZE]
    small_mask = ope[STRATUM_COL].isin(small.index)
    return {
        "definition": (
            f"{CPV_DIV_COL} (CPV[:5]) x {COHORT_COL} (Halbjahr aus DT_DISPATCH) x "
            f"{MISSING_PATTERN_COL} (NaN-Bitmuster ueber {PROCESS_COLS})"
        ),
        "n_strata": int(len(sizes)),
        "n_strata_below_min": int(len(small)),
        "n_records_unpermuted": int(small_mask.sum()),
        "n_placeholder_unpermuted": int((small_mask & ope[PH_COL]).sum()),
        "min_stratum_size": MIN_STRATUM_SIZE,
        "n_cpv_divisions": int(ope[CPV_DIV_COL].nunique()),
        "n_cohorts": int(ope[COHORT_COL].nunique()),
        "cohorts": sorted(ope[COHORT_COL].unique().tolist()),
        "n_missing_patterns": int(ope[MISSING_PATTERN_COL].nunique()),
        "missing_patterns": {
            str(k): int(v) for k, v in ope[MISSING_PATTERN_COL].value_counts().items()
        },
        "stratum_size_quantiles": {
            "min": int(sizes.min()),
            "p25": float(sizes.quantile(0.25)),
            "median": float(sizes.median()),
            "p75": float(sizes.quantile(0.75)),
            "max": int(sizes.max()),
        },
    }


# --------------------------------------------------------------------------- #
# Permutations-Bausteine (vektorisiert)                                        #
# --------------------------------------------------------------------------- #


def permute_within_strata(strata: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Zufaellige Permutation, die jedes Stratum auf sich selbst abbildet.

    Rueckgabe perm mit: Record i erhaelt das Wertkanal-Tripel von Record perm[i].
    Records in Strata der Groesse 1 bilden auf sich selbst ab (perm[i] == i).

    Umsetzung: Zwei lexsort-Laeufe -- einmal (Stratum, Originalposition), einmal
    (Stratum, Zufallsschluessel). Beide sortieren dieselben Stratum-Bloecke in derselben
    Blockreihenfolge, nur die Reihenfolge innerhalb des Blocks unterscheidet sich.

    Args:
        strata: Integer-Stratum-Codes je Record (Laenge n)
        rng: numpy Generator (Seed vom Aufrufer)

    Returns:
        Index-Array perm der Laenge n
    """
    n = len(strata)
    base_order = np.lexsort((np.arange(n), strata))
    random_order = np.lexsort((rng.random(n), strata))
    perm = np.empty(n, dtype=np.int64)
    perm[base_order] = random_order
    return perm


def process_channel_sums(ope: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Summe + Anzahl non-NaN der fuenf Prozessindikatoren je Record (einmalig)."""
    values = ope[PROCESS_COLS].to_numpy(dtype=float)
    return np.nansum(values, axis=1), (~np.isnan(values)).sum(axis=1)


def composite_from_channels(
    proc_sum: np.ndarray, proc_cnt: np.ndarray, ind5: np.ndarray, ind6: np.ndarray
) -> np.ndarray:
    """7er-Composite = Mittel skipna ueber Prozesskanal + (ind_5, ind_6).

    Identisch zu DataFrame[INDICATOR_COLS].mean(axis=1, skipna=True): NaN-Indikatoren
    fallen aus Zaehler UND Nenner. Alle sieben NaN -> Composite NaN.
    """
    value_sum = np.nan_to_num(ind5, nan=0.0) + np.nan_to_num(ind6, nan=0.0)
    value_cnt = (~np.isnan(ind5)).astype(np.int64) + (~np.isnan(ind6)).astype(np.int64)
    total_cnt = proc_cnt + value_cnt
    composite = np.full(len(proc_sum), np.nan, dtype=float)
    valid = total_cnt > 0
    composite[valid] = (proc_sum[valid] + value_sum[valid]) / total_cnt[valid]
    return composite


def select_top_n_positions(composite: np.ndarray, ids: np.ndarray, n: int) -> np.ndarray:
    """Positionen der n hoechsten Composite-Werte; Ties nach ID aufsteigend, NaN zuletzt.

    Entspricht select_top_n_open_procedure (sort_values([score, ID], [False, True],
    mergesort) + head(n)).
    """
    filled = np.where(np.isnan(composite), -np.inf, composite)
    order = np.lexsort((ids, -filled))
    return order[:n]


def retention_metrics(
    ph_top: np.ndarray, rank5_top: np.ndarray, pct5_top: np.ndarray, thresholds: dict[str, int]
) -> np.ndarray:
    """Kenngroessen (METRIC_KEYS) fuer die Platzhalter-Records einer Top-N-Auswahl.

    Args:
        ph_top: Platzhalter-Flags der Top-N (bool, Laenge N)
        rank5_top: 5er-Raenge der Top-N (fix vorab berechnet)
        pct5_top: 5er-Perzentile der Top-N
        thresholds: budget_thresholds(n_ope), genutzt: top_50, top_500, top_1pct

    Returns:
        float-Array in METRIC_KEYS-Reihenfolge; Anteile/Median NaN bei 0 Platzhaltern
    """
    ranks = rank5_top[ph_top]
    n_ph = len(ranks)
    n50 = float((ranks <= thresholds["top_50"]).sum())
    n500 = float((ranks <= thresholds["top_500"]).sum())
    n1 = float((ranks <= thresholds["top_1pct"]).sum())
    if n_ph == 0:
        shares = (np.nan, np.nan, np.nan)
        median_pct = np.nan
    else:
        shares = (n50 / n_ph, n500 / n_ph, n1 / n_ph)
        median_pct = float(np.median(pct5_top[ph_top]))
    return np.array([float(n_ph), n50, n500, n1, *shares, median_pct], dtype=float)


# --------------------------------------------------------------------------- #
# Null-Lauf                                                                    #
# --------------------------------------------------------------------------- #


class PermutationInputs:
    """Einmalig vorbereitete Arrays fuer den Permutationslauf (read-only)."""

    def __init__(self, ope: pd.DataFrame, n_top: int) -> None:
        required = [ID_COL, IND5_COL, IND6_COL, PH_COL, STRATUM_COL, f"{SCORE_5_COL}_rank"]
        missing = [c for c in required if c not in ope.columns]
        if missing:
            raise KeyError(f"PermutationInputs: Spalten fehlen {missing}")
        self.n_top = n_top
        self.n = len(ope)
        self.ids = ope[ID_COL].to_numpy()
        self.ind5 = ope[IND5_COL].to_numpy(dtype=float)
        self.ind6 = ope[IND6_COL].to_numpy(dtype=float)
        self.ph = ope[PH_COL].to_numpy(dtype=bool)
        self.strata = pd.factorize(ope[STRATUM_COL])[0].astype(np.int64)
        self.proc_sum, self.proc_cnt = process_channel_sums(ope)
        self.rank5 = ope[f"{SCORE_5_COL}_rank"].to_numpy(dtype=float)
        self.pct5 = ope[f"{SCORE_5_COL}_percentile"].to_numpy(dtype=float)
        self.thresholds = budget_thresholds(self.n)

    def evaluate(self, perm: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Composite + Top-N + Kenngroessen fuer eine Permutation perm des Wertkanals."""
        composite = composite_from_channels(
            self.proc_sum, self.proc_cnt, self.ind5[perm], self.ind6[perm]
        )
        top = select_top_n_positions(composite, self.ids, self.n_top)
        ph_top = self.ph[perm][top]
        metrics = retention_metrics(ph_top, self.rank5[top], self.pct5[top], self.thresholds)
        return metrics, top


def run_null(inputs: PermutationInputs, n_perm: int, seed: int, stratified: bool) -> np.ndarray:
    """Null-Matrix (n_perm x len(METRIC_KEYS)); stratified=False = globale Permutation."""
    if n_perm < 1:
        raise ValueError("n_perm muss >= 1 sein")
    rng = np.random.default_rng(seed)
    strata = inputs.strata if stratified else np.zeros(inputs.n, dtype=np.int64)
    null = np.empty((n_perm, len(METRIC_KEYS)), dtype=float)
    for b in range(n_perm):
        perm = permute_within_strata(strata, rng)
        null[b], _ = inputs.evaluate(perm)
    return null


def permutation_p_values(observed: float, null: np.ndarray) -> dict[str, object]:
    """Ein- und zweiseitige Permutations-p-Werte mit +1-Korrektur (Phipson & Smyth 2010).

    p_ge = (1 + #{null >= obs}) / (B + 1), p_le analog; zweiseitig = min(1, 2 * min(p_ge,
    p_le)). NaN-Eintraege der Null (z.B. Median bei 0 Platzhaltern) werden ausgeschlossen
    und gezaehlt. Bei 0 gueltigen Werten oder NaN-Beobachtung: p None.
    """
    valid = null[np.isfinite(null)]
    n_valid = int(len(valid))
    if n_valid == 0 or not np.isfinite(observed):
        return {"p_ge": None, "p_le": None, "p_two_sided": None, "n_valid": n_valid}
    p_ge = (1 + int((valid >= observed).sum())) / (n_valid + 1)
    p_le = (1 + int((valid <= observed).sum())) / (n_valid + 1)
    return {
        "p_ge": round(p_ge, 6),
        "p_le": round(p_le, 6),
        "p_two_sided": round(min(1.0, 2 * min(p_ge, p_le)), 6),
        "n_valid": n_valid,
    }


def summarize_null(null: np.ndarray) -> dict[str, object]:
    """Mittel, SD (ddof=1), 2,5/97,5-Perzentil, min, max ueber die gueltigen Null-Werte."""
    valid = null[np.isfinite(null)]
    if len(valid) == 0:
        return {
            "mean": None,
            "sd": None,
            "q025": None,
            "q975": None,
            "min": None,
            "max": None,
            "n_valid": 0,
        }
    sd = float(np.std(valid, ddof=1)) if len(valid) > 1 else 0.0
    return {
        "mean": round(float(valid.mean()), 4),
        "sd": round(sd, 4),
        "q025": round(float(np.quantile(valid, 0.025)), 4),
        "q975": round(float(np.quantile(valid, 0.975)), 4),
        "min": round(float(valid.min()), 4),
        "max": round(float(valid.max()), 4),
        "n_valid": int(len(valid)),
    }


def classify_position(observed: float, summary: dict[str, object]) -> str:
    """'within' / 'below' / 'above' relativ zum 2,5-97,5-Intervall der Null."""
    q025, q975 = summary["q025"], summary["q975"]
    if q025 is None or q975 is None or not np.isfinite(observed):
        return "undefined"
    if observed < float(q025):
        return "below"
    if observed > float(q975):
        return "above"
    return "within"


def compare_to_null(observed: np.ndarray, null: np.ndarray) -> dict[str, dict[str, object]]:
    """Je METRIC_KEY: beobachtet, Null-Summary, p-Werte, Lage."""
    out: dict[str, dict[str, object]] = {}
    for j, key in enumerate(METRIC_KEYS):
        summary = summarize_null(null[:, j])
        obs = float(observed[j])
        out[key] = {
            "observed": None if not np.isfinite(obs) else round(obs, 4),
            "null": summary,
            "p_values": permutation_p_values(obs, null[:, j]),
            "position": classify_position(obs, summary),
        }
    return out


def prepare_open_procedure(scores: pd.DataFrame, clean: pd.DataFrame) -> pd.DataFrame:
    """OPE-Universum mit 5er-Score, festen Raengen, Strata und PH-Flag."""
    merged = join_scores_with_metadata(scores, clean)
    ope = merged[merged["TOP_TYPE"] == "OPE"].reset_index(drop=True)
    ope = compute_valuefree_scores(ope)
    ope = rank_and_percentile(ope, SCORE_5_COL)
    return attach_strata(ope, clean)


def build_permutation_null(
    scores: pd.DataFrame,
    clean: pd.DataFrame,
    n_perm: int = DEFAULT_N_PERM,
    seed: int = DEFAULT_SEED,
    n_top: int = DEFAULT_N_TOP,
) -> dict[str, object]:
    """Vollstaendige B1.1b-Analyse: beobachtet vs. stratifizierte + globale Null.

    Beobachtung = Identitaets-Permutation durch dieselbe Pipeline. Ob die dabei gewaehlten
    Top-N mit der Paper-Selektion (integrity_index) uebereinstimmen, wird gemeldet
    (observed_top_matches_paper_selection), nicht erzwungen.
    """
    ope = prepare_open_procedure(scores, clean)
    inputs = PermutationInputs(ope, n_top)

    identity = np.arange(inputs.n, dtype=np.int64)
    observed, observed_top = inputs.evaluate(identity)
    paper_top = select_top_n_open_procedure(join_scores_with_metadata(scores, clean), n=n_top)[
        ID_COL
    ].tolist()
    observed_ids = inputs.ids[observed_top].tolist()

    null_strat = run_null(inputs, n_perm, seed, stratified=True)
    null_global = run_null(inputs, n_perm, seed, stratified=False)

    return {
        "n_ope": int(inputs.n),
        "n_top": int(n_top),
        "n_perm": int(n_perm),
        "seed": int(seed),
        "budget_thresholds": inputs.thresholds,
        "metric_keys": list(METRIC_KEYS),
        "retention_keys": list(RETENTION_KEYS),
        "permuted_unit": list(VALUE_CHANNEL_COLS),
        "fixed_process_cols": list(PROCESS_COLS),
        "strata": strata_summary(ope),
        "observed": {
            k: (None if not np.isfinite(v) else round(float(v), 4))
            for k, v in zip(METRIC_KEYS, observed)
        },
        "observed_top_matches_paper_selection": observed_ids == paper_top,
        "observed_top_overlap_with_paper": int(len(set(observed_ids) & set(paper_top))),
        "stratified": compare_to_null(observed, null_strat),
        "global": compare_to_null(observed, null_global),
        "null_draws": {
            "stratified": {k: null_strat[:, j].tolist() for j, k in enumerate(METRIC_KEYS)},
            "global": {k: null_global[:, j].tolist() for j, k in enumerate(METRIC_KEYS)},
        },
    }
