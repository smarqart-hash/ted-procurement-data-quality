"""C1c: Konvergente Validitaet gegen OpenTender/DIGIWHIST-Indikatoren (Minor Revision R2, R3).

Vergleicht auf denselben DE-CPV-45-Notices die publizierten OpenTender-Integritaets-
indikatoren (INTEGRITY_*, Skala 0–100, 100 = kein Risiko) mit (i) unseren v1.2-Indikatoren,
(ii) dem CRI-Proxy (`cri_proxy.py`) und (iii) den Composites. Zusaetzlich prueft der
Platzhalter-Ingestion-Check, ob OpenTender fuer unsere Platzhalter-Notices (VALUE_EURO < 100)
den Scheinwert als finalPrice uebernimmt.

Grenze: OpenTender rechnet auf derselben TED-Quelle. Das ist konvergente Validitaet gegen
das publizierte System, keine Ground-Truth-Validitaet.

Skalenrichtung wird empirisch verifiziert (verify_scale_direction), bevor die Werte per
risk = (100 - value) / 100 auf die Risikoskala 0–1 gebracht werden.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from scripts.analysis.cri_convergence import (
    INTEGRITY_INDEX_COL,
    PROCESS_COLS,
    SEVEN_COLS,
    mean_composite,
    rank_metrics,
)
from scripts.analysis.extract_opentender_de import (
    INTEGRITY_SHORT_NAMES,
    STATUS_CALCULATED,
    indicator_status_col,
    indicator_value_col,
)

NOTICE_COL = "ID_NOTICE_CAN"
OT_INTEGRITY_SHORTS: list[str] = list(INTEGRITY_SHORT_NAMES.values())
INTEGRITY_SHORT_NAMES_INVERSE: dict[str, str] = {v: k for k, v in INTEGRITY_SHORT_NAMES.items()}
VALUE_MISSING_SHORT = "value_missing"
RISK_SHORTS: list[str] = [*OT_INTEGRITY_SHORTS, VALUE_MISSING_SHORT]

# Composite-Varianten: alle verfuegbaren INTEGRITY-Risiken vs. die vier Kern-Gegenstuecke
OT_COMPOSITE_VARIANTS: dict[str, list[str]] = {
    "ot_integrity_all6": list(OT_INTEGRITY_SHORTS),
    "ot_integrity_core4": [
        "single_bid",
        "procedure_type",
        "call_for_tender_publication",
        "decision_period",
    ],
}
OUR_COMPOSITES: dict[str, str] = {
    "cri_composite_4": "cri_composite",
    "process_composite_5": "process_composite_5",
    "integrity_index_7": INTEGRITY_INDEX_COL,
}

# Komponentenpaare: (Label, OT-Risiko-Kurzname, unsere Spalte)
COMPONENT_PAIRS: list[tuple[str, str, str]] = [
    ("single_bid_vs_ind_1", "single_bid", "ind_1_single_bidder"),
    ("single_bid_vs_cri_single_bidder", "single_bid", "cri_single_bidder"),
    ("procedure_type_vs_cri_procedure_type", "procedure_type", "cri_procedure_type"),
    ("call_for_tender_vs_cri_no_call", "call_for_tender_publication", "cri_no_call"),
    ("decision_period_vs_ind_2", "decision_period", "ind_2_short_deadline"),
    ("decision_period_vs_cri_decision_period", "decision_period", "cri_decision_period"),
]
# Ohne Gegenstueck im Framework: nur Verteilung berichten
UNMATCHED_OT_SHORTS: list[str] = ["advertisement_period", "multiple_valid_bids"]

# Binaere Paare: (Label, OT-Bool-Definition, unsere Bool-Definition)
BINARY_THRESHOLD = 0.5
PLACEHOLDER_CUTOFF = 100.0
PRICE_EQUAL_TOLERANCE = 0.005
MIN_PAIRS = 3


def risk_col(short: str) -> str:
    """Spaltenname des Risiko-skalierten OT-Indikators."""
    return f"ot_risk_{short}"


def to_risk_scale(values: pd.Series) -> pd.Series:
    """OT-Skala (100 = kein Risiko) -> Risikoskala 0–1 (1 = maximales Risiko)."""
    return (100.0 - values.astype(float)) / 100.0


def add_risk_columns(ot: pd.DataFrame) -> pd.DataFrame:
    """Ergaenzt ot_risk_<short> fuer alle INTEGRITY-Indikatoren + value_missing.

    Nur status == CALCULATED wird uebernommen; alles andere -> NaN.
    """
    result = ot.copy()
    for short in RISK_SHORTS:
        value = result[indicator_value_col(short)]
        calculated = result[indicator_status_col(short)] == STATUS_CALCULATED
        result[risk_col(short)] = to_risk_scale(value).where(calculated & value.notna())
    return result


def select_one_tender_per_notice(ot: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Regel bei Mehrfachzuordnung Notice -> Tender.

    Behalte je notice_id den Tender mit den meisten CALCULATED-INTEGRITY-Indikatoren;
    Tiebreak persistent_id aufsteigend (stabiler Sort, deterministisch).

    Returns:
        (df mit eindeutiger notice_id als ID_NOTICE_CAN, Statistik).
    """
    status_cols = [indicator_status_col(s) for s in OT_INTEGRITY_SHORTS]
    work = ot.copy()
    work["_n_calculated"] = (work[status_cols] == STATUS_CALCULATED).sum(axis=1)
    work = work.sort_values(
        ["notice_id", "_n_calculated", "persistent_id"],
        ascending=[True, False, True],
        kind="mergesort",
    )
    tenders_per_notice = work.groupby("notice_id")["persistent_id"].nunique()
    selected = work.drop_duplicates("notice_id", keep="first").drop(columns=["_n_calculated"])
    selected = selected.rename(columns={"notice_id": NOTICE_COL}).reset_index(drop=True)
    stats_out = {
        "n_rows_in": int(len(ot)),
        "n_notices": int(len(selected)),
        "n_notices_multi_tender": int((tenders_per_notice > 1).sum()),
        "max_tenders_per_notice": int(tenders_per_notice.max()) if len(work) else 0,
        "n_rows_dropped": int(len(ot) - len(selected)),
        "rule": "je notice_id Tender mit den meisten CALCULATED-INTEGRITY-Indikatoren, "
        "Tiebreak persistent_id aufsteigend",
    }
    return selected, stats_out


def _group_mean(values: pd.Series, mask: pd.Series) -> float:
    subset = values[mask & values.notna()]
    return float(subset.mean()) if len(subset) else float("nan")


def _share(values: pd.Series, mask: pd.Series, target: float) -> float:
    subset = values[mask & values.notna()]
    return float((subset == target).mean()) if len(subset) else float("nan")


def _verdict(lower: float, higher: float) -> bool | None:
    """True wenn 'higher' > 'lower' (100 = kein Risiko bestaetigt); None bei NaN."""
    if np.isnan(lower) or np.isnan(higher):
        return None
    return bool(higher > lower)


def verify_scale_direction(ot_notice: pd.DataFrame) -> dict:
    """Empirische Skalenpruefung: gilt 100 = kein Risiko?

    Kriterien (jeweils auf CALCULATED-Werten):
    - single_bid: Mittel bei bids_count_min == 1 vs. >= 2
    - procedure_type: Mittel OPEN vs. NEGOTIATED_WITHOUT_PUBLICATION
    - call_for_tender_publication: Mittel mit vs. ohne CONTRACT_NOTICE-Publikation
    - value_missing: Mittel bei finalPrice vorhanden vs. fehlend
    - decision_period: nur Verteilung (kein direkter Rohwert-Anker)
    """

    def calculated(short: str) -> pd.Series:
        value = ot_notice[indicator_value_col(short)]
        return value.where(ot_notice[indicator_status_col(short)] == STATUS_CALCULATED)

    sb = calculated("single_bid")
    single = ot_notice["bids_count_min"] == 1
    multi = ot_notice["bids_count_min"] >= 2
    single_bid = {
        "n_single": int((single & sb.notna()).sum()),
        "n_multi": int((multi & sb.notna()).sum()),
        "mean_value_bids_min_1": _group_mean(sb, single),
        "mean_value_bids_min_ge2": _group_mean(sb, multi),
        "share_value_0_bids_min_1": _share(sb, single, 0.0),
        "share_value_100_bids_min_ge2": _share(sb, multi, 100.0),
    }
    single_bid["verified_100_is_no_risk"] = _verdict(
        single_bid["mean_value_bids_min_1"], single_bid["mean_value_bids_min_ge2"]
    )

    pt = calculated("procedure_type")
    proc = ot_notice["procedure_type"]
    procedure_type = {
        "mean_value_by_procedure_type": {
            str(k): float(v) for k, v in pt.groupby(proc).mean().dropna().items()
        },
        "n_by_procedure_type": {str(k): int(v) for k, v in proc.value_counts().items()},
    }
    procedure_type["verified_100_is_no_risk"] = _verdict(
        _group_mean(pt, proc == "NEGOTIATED_WITHOUT_PUBLICATION"),
        _group_mean(pt, proc == "OPEN"),
    )

    cft = calculated("call_for_tender_publication")
    has_notice = ot_notice["n_pub_contract_notice"] > 0
    call_for_tender = {
        "n_with_contract_notice": int((has_notice & cft.notna()).sum()),
        "n_without_contract_notice": int((~has_notice & cft.notna()).sum()),
        "mean_value_with_contract_notice": _group_mean(cft, has_notice),
        "mean_value_without_contract_notice": _group_mean(cft, ~has_notice),
    }
    call_for_tender["verified_100_is_no_risk"] = _verdict(
        call_for_tender["mean_value_without_contract_notice"],
        call_for_tender["mean_value_with_contract_notice"],
    )

    vm = calculated(VALUE_MISSING_SHORT)
    price_present = ot_notice["final_price_net_amount"].notna()
    value_missing = {
        "n_price_present": int((price_present & vm.notna()).sum()),
        "n_price_absent": int((~price_present & vm.notna()).sum()),
        "mean_value_price_present": _group_mean(vm, price_present),
        "mean_value_price_absent": _group_mean(vm, ~price_present),
    }
    value_missing["verified_100_is_present"] = _verdict(
        value_missing["mean_value_price_absent"], value_missing["mean_value_price_present"]
    )

    dp = calculated("decision_period")
    decision_period = {
        "value_distribution": {
            str(k): int(v) for k, v in dp.value_counts(dropna=True).sort_index().items()
        },
        "note": "kein Rohwert-Anker im Export; Richtung per Systemkonvention der "
        "uebrigen Indikatoren angenommen",
    }

    verdicts = [
        single_bid["verified_100_is_no_risk"],
        procedure_type["verified_100_is_no_risk"],
        call_for_tender["verified_100_is_no_risk"],
        value_missing["verified_100_is_present"],
    ]
    return {
        "single_bid": single_bid,
        "procedure_type": procedure_type,
        "call_for_tender_publication": call_for_tender,
        "value_missing": value_missing,
        "decision_period": decision_period,
        "all_verified": all(v is True for v in verdicts),
        "n_criteria_undecidable": int(sum(v is None for v in verdicts)),
        "risk_transform": "risk = (100 - value) / 100",
    }


def build_notice_meta(df_notices: pd.DataFrame, clean_dedup: pd.DataFrame) -> pd.DataFrame:
    """Notice-Level-Metadaten: YEAR, NUMBER_OFFERS (min ueber Lose), VALUE_EURO (erstes Los).

    VALUE_EURO folgt der B1-Konvention (deduplicate_clean, erstes Los) fuer die
    Platzhalter-Maske; NUMBER_OFFERS ist das Minimum aus aggregate_to_notice_level.
    """
    if df_notices[NOTICE_COL].duplicated().any():
        raise ValueError("df_notices hat duplizierte ID_NOTICE_CAN")
    if clean_dedup[NOTICE_COL].duplicated().any():
        raise ValueError("clean_dedup hat duplizierte ID_NOTICE_CAN")
    meta = df_notices[[NOTICE_COL, "YEAR", "NUMBER_OFFERS"]].merge(
        clean_dedup[[NOTICE_COL, "VALUE_EURO"]], on=NOTICE_COL, how="left"
    )
    if len(meta) != len(df_notices):
        raise ValueError("build_notice_meta: Join hat Zeilenzahl veraendert")
    return meta


def is_placeholder(value_euro: pd.Series) -> pd.Series:
    """Platzhalter-Maske: VALUE_EURO < 100 UND nicht NULL (B1-Konvention)."""
    return (value_euro < PLACEHOLDER_CUTOFF) & value_euro.notna()


def join_benchmark(
    ot_notice: pd.DataFrame,
    scores: pd.DataFrame,
    cri: pd.DataFrame,
    notice_meta: pd.DataFrame,
) -> pd.DataFrame:
    """Inner Join OT (Notice-eindeutig) x Scores x CRI x Meta ueber ID_NOTICE_CAN.

    Kein reliable-Filter hier (der Platzhalter-Check nutzt alle Matches); Spalte
    `reliable` bleibt erhalten.
    """
    for name, frame in (("ot_notice", ot_notice), ("scores", scores), ("cri", cri)):
        if frame[NOTICE_COL].duplicated().any():
            raise ValueError(f"{name} hat duplizierte ID_NOTICE_CAN")
    required = [INTEGRITY_INDEX_COL, "reliable", *SEVEN_COLS]
    missing = [c for c in required if c not in scores.columns]
    if missing:
        raise ValueError(f"scores fehlen Spalten: {missing}")
    cri_cols = [
        NOTICE_COL,
        "cri_single_bidder",
        "cri_procedure_type",
        "cri_no_call",
        "cri_decision_period",
        "cri_composite",
    ]
    merged = (
        ot_notice.merge(scores[[NOTICE_COL, *required]], on=NOTICE_COL, how="inner")
        .merge(cri[cri_cols], on=NOTICE_COL, how="inner")
        .merge(notice_meta, on=NOTICE_COL, how="left")
    )
    merged["process_composite_5"] = mean_composite(merged, PROCESS_COLS)
    merged["is_placeholder"] = is_placeholder(merged["VALUE_EURO"])
    return merged.reset_index(drop=True)


def match_statistics(
    merged: pd.DataFrame, scores: pd.DataFrame, notice_meta: pd.DataFrame, ot_notice: pd.DataFrame
) -> dict:
    """Match-Rate je Jahr (Framework-Seite) plus OT-seitige Abdeckung."""
    framework = scores[[NOTICE_COL, "reliable"]].merge(
        notice_meta[[NOTICE_COL, "YEAR"]], on=NOTICE_COL, how="left"
    )
    matched_ids = set(merged[NOTICE_COL])
    framework["matched"] = framework[NOTICE_COL].isin(matched_ids)
    per_year: list[dict] = []
    for year, grp in framework.groupby("YEAR", dropna=False):
        reliable = grp[grp["reliable"].astype(bool)]
        per_year.append(
            {
                "year": int(year) if pd.notna(year) else None,
                "n_framework_notices": int(len(grp)),
                "n_matched": int(grp["matched"].sum()),
                "match_rate": float(grp["matched"].mean()) if len(grp) else float("nan"),
                "n_framework_reliable": int(len(reliable)),
                "n_matched_reliable": int(reliable["matched"].sum()),
                "match_rate_reliable": (
                    float(reliable["matched"].mean()) if len(reliable) else float("nan")
                ),
            }
        )
    ot_ids = ot_notice[NOTICE_COL]
    ot_year = (ot_ids // 10**6).astype(int)
    in_window = ot_year.between(2018, 2023)
    framework_ids = set(scores[NOTICE_COL])
    return {
        "per_year": per_year,
        "n_framework_total": int(len(framework)),
        "n_matched_total": int(framework["matched"].sum()),
        "match_rate_total": float(framework["matched"].mean()),
        "n_matched_reliable_total": int(
            framework.loc[framework["reliable"].astype(bool), "matched"].sum()
        ),
        "ot_side": {
            "n_ot_award_notices": int(len(ot_ids)),
            "n_ot_award_notices_2018_2023": int(in_window.sum()),
            "n_ot_in_framework_2018_2023": int(ot_ids[in_window].isin(framework_ids).sum()),
            "share_ot_in_framework_2018_2023": (
                float(ot_ids[in_window].isin(framework_ids).mean())
                if in_window.any()
                else float("nan")
            ),
        },
        "min_year_match_rate_reliable": min(
            (r["match_rate_reliable"] for r in per_year if r["year"] is not None),
            default=float("nan"),
        ),
    }


def cohen_kappa(a: pd.Series, b: pd.Series) -> float:
    """Cohen's kappa fuer zwei boolesche Reihen gleicher Laenge."""
    a_arr = a.to_numpy(dtype=bool)
    b_arr = b.to_numpy(dtype=bool)
    n = len(a_arr)
    if n == 0:
        return float("nan")
    observed = float((a_arr == b_arr).mean())
    p_a = a_arr.mean()
    p_b = b_arr.mean()
    expected = p_a * p_b + (1 - p_a) * (1 - p_b)
    if expected >= 1.0:
        return float("nan")
    return float((observed - expected) / (1 - expected))


def binary_agreement(a: pd.Series, b: pd.Series) -> dict:
    """Agreement-Rate, Cohen's kappa und 2x2-Zaehlung (pairwise ohne NaN)."""
    valid = pd.concat([a.rename("a"), b.rename("b")], axis=1).dropna()
    a_bool = valid["a"].astype(bool)
    b_bool = valid["b"].astype(bool)
    n = int(len(valid))
    if n == 0:
        return {"n": 0, "agreement": float("nan"), "kappa": float("nan")}
    return {
        "n": n,
        "agreement": float((a_bool == b_bool).mean()),
        "kappa": cohen_kappa(a_bool, b_bool),
        "both_true": int((a_bool & b_bool).sum()),
        "ot_only": int((a_bool & ~b_bool).sum()),
        "ours_only": int((~a_bool & b_bool).sum()),
        "both_false": int((~a_bool & ~b_bool).sum()),
        "share_ot_true": float(a_bool.mean()),
        "share_ours_true": float(b_bool.mean()),
    }


def spearman_pair(a: pd.Series, b: pd.Series) -> dict:
    """Spearman rho + p (pairwise ohne NaN); NaN bei n < 3."""
    valid = pd.concat([a.rename("a"), b.rename("b")], axis=1).dropna()
    n = int(len(valid))
    if n < MIN_PAIRS or valid["a"].nunique() < 2 or valid["b"].nunique() < 2:
        return {"n_pairs": n, "spearman_rho": float("nan"), "spearman_p": float("nan")}
    rho, p = stats.spearmanr(valid["a"], valid["b"])
    return {"n_pairs": n, "spearman_rho": float(rho), "spearman_p": float(p)}


def binary_pair_definitions(merged: pd.DataFrame) -> list[tuple[str, pd.Series, pd.Series, str]]:
    """Binaere Paare mit dokumentierter Binarisierung.

    - single_bid: OT-Risiko >= 0.5 (Mehrheit der Lose Einzelbieter) vs. TED NUMBER_OFFERS
      (Minimum ueber Lose) == 1 — Rohdaten-Abgleich, kein Score-Abgleich.
    - procedure_type: OT-Risiko > 0 vs. cri_procedure_type > 0 (nicht-offenes Verfahren).
    - call_for_tender: OT-Risiko >= 0.5 vs. cri_no_call == 1.
    """
    sb = merged[risk_col("single_bid")]
    pt = merged[risk_col("procedure_type")]
    cft = merged[risk_col("call_for_tender_publication")]
    offers = merged["NUMBER_OFFERS"]
    return [
        (
            "single_bid_binary_vs_number_offers_eq_1",
            (sb >= BINARY_THRESHOLD).where(sb.notna()),
            (offers == 1).where(offers.notna()),
            "OT risk >= 0.5 vs. NUMBER_OFFERS(min) == 1",
        ),
        (
            "procedure_type_binary_vs_cri_procedure_type_gt_0",
            (pt > 0).where(pt.notna()),
            (merged["cri_procedure_type"] > 0).where(merged["cri_procedure_type"].notna()),
            "OT risk > 0 vs. cri_procedure_type > 0",
        ),
        (
            "call_for_tender_binary_vs_cri_no_call",
            (cft >= BINARY_THRESHOLD).where(cft.notna()),
            (merged["cri_no_call"] == 1).where(merged["cri_no_call"].notna()),
            "OT risk >= 0.5 vs. cri_no_call == 1",
        ),
    ]


def component_comparisons(merged: pd.DataFrame) -> dict:
    """Spearman je Komponentenpaar, Kontingenz je binaerem Paar, Verteilung ohne Gegenstueck."""
    spearman_rows: list[dict] = []
    for label, short, our_col in COMPONENT_PAIRS:
        spearman_rows.append(
            {
                "pair": label,
                "ot_indicator": INTEGRITY_SHORT_NAMES_INVERSE[short],
                "our_column": our_col,
                **spearman_pair(merged[risk_col(short)], merged[our_col]),
            }
        )
    binary_rows: list[dict] = []
    for label, a, b, definition in binary_pair_definitions(merged):
        binary_rows.append({"pair": label, "definition": definition, **binary_agreement(a, b)})
    unmatched: list[dict] = []
    for short in UNMATCHED_OT_SHORTS:
        risk = merged[risk_col(short)]
        unmatched.append(
            {
                "ot_indicator": INTEGRITY_SHORT_NAMES_INVERSE[short],
                "n_calculated": int(risk.notna().sum()),
                "mean_risk": float(risk.mean()) if risk.notna().any() else float("nan"),
                "risk_distribution": {
                    f"{k:.4f}": int(v)
                    for k, v in risk.value_counts(dropna=True).sort_index().items()
                },
                "note": "kein Gegenstueck im Framework — nur Verteilung berichtet",
            }
        )
    return {"spearman": spearman_rows, "binary": binary_rows, "unmatched": unmatched}


def ot_composite(merged: pd.DataFrame, shorts: list[str]) -> pd.Series:
    """Mittel (skipna) der Risiko-skalierten OT-Indikatoren; nur CALCULATED zaehlen."""
    return merged[[risk_col(s) for s in shorts]].mean(axis=1, skipna=True)


def composite_comparisons(merged: pd.DataFrame) -> list[dict]:
    """OT-Composite (2 Varianten) vs. cri_composite / Prozess-Composite / integrity_index."""
    rows: list[dict] = []
    for variant, shorts in OT_COMPOSITE_VARIANTS.items():
        ot_series = ot_composite(merged, shorts)
        available = merged[[risk_col(s) for s in shorts]].notna()
        components_used = {s: int(available[risk_col(s)].sum()) for s in shorts}
        for our_name, our_col in OUR_COMPOSITES.items():
            rows.append(
                {
                    "ot_composite": variant,
                    "ot_components_n_calculated": components_used,
                    "our_composite": our_name,
                    **rank_metrics(ot_series, merged[our_col]),
                }
            )
    return rows


def _price_summary(prices: pd.Series) -> dict:
    """Verteilungskennzahlen einer Preisreihe (nicht-NaN)."""
    present = prices.dropna()
    if len(present) == 0:
        return {"n_present": 0}
    return {
        "n_present": int(len(present)),
        "share_lt_100": float((present < PLACEHOLDER_CUTOFF).mean()),
        "share_le_1": float((present <= 1.0).mean()),
        "median": float(present.median()),
        "p10": float(present.quantile(0.10)),
        "p90": float(present.quantile(0.90)),
        "top_values": {
            f"{k:.2f}": int(v) for k, v in present.round(2).value_counts().head(5).items()
        },
    }


def placeholder_ingestion_check(merged: pd.DataFrame) -> dict:
    """Uebernimmt OpenTender unsere Platzhalterwerte als finalPrice?

    Gruppen: placeholder (VALUE_EURO < 100 & notna), regular (>= 100), null (VALUE_EURO NaN).
    Je Gruppe: finalPrice-Verfuegbarkeit, Anteil < 100 EUR, Gleichheit mit TED-VALUE_EURO,
    TRANSPARENCY_VALUE_MISSING-Anteil 'missing' (Wert 0), digiwhistPrice analog.
    """
    value = merged["VALUE_EURO"]
    groups = {
        "placeholder": merged["is_placeholder"],
        "regular": value.notna() & (value >= PLACEHOLDER_CUTOFF),
        "null": value.isna(),
    }
    final_price = merged["final_price_net_amount"]
    final_eur = merged["final_price_net_amount_eur"]
    digiwhist = merged["digiwhist_price_net_amount_eur"]
    vm_risk = merged[risk_col(VALUE_MISSING_SHORT)]
    per_group: dict[str, dict] = {}
    for name, mask in groups.items():
        sub = merged[mask]
        fp = final_price[mask]
        equal = ((fp - value[mask]).abs() < PRICE_EQUAL_TOLERANCE) & fp.notna()
        vm_valid = vm_risk[mask].dropna()
        per_group[name] = {
            "n": int(len(sub)),
            "share_final_price_null": float(fp.isna().mean()) if len(sub) else float("nan"),
            "share_final_price_equals_ted_value": (
                float(equal[fp.notna()].mean()) if fp.notna().any() else float("nan")
            ),
            "final_price_net_amount": _price_summary(fp),
            "final_price_net_amount_eur": _price_summary(final_eur[mask]),
            "digiwhist_price_net_amount_eur": _price_summary(digiwhist[mask]),
            "share_value_missing_flag": (
                float((vm_valid == 1.0).mean()) if len(vm_valid) else float("nan")
            ),
            "n_value_missing_calculated": int(len(vm_valid)),
        }
    present_all = final_price.dropna()
    return {
        "groups": per_group,
        "overall": {
            "n_matched": int(len(merged)),
            "n_final_price_present": int(len(present_all)),
            "share_final_price_lt_100_of_present": (
                float((present_all < PLACEHOLDER_CUTOFF).mean())
                if len(present_all)
                else float("nan")
            ),
            "share_final_price_lt_100_of_all": (
                float((final_price < PLACEHOLDER_CUTOFF).fillna(False).mean())
                if len(merged)
                else float("nan")
            ),
            "n_final_price_lt_100": int((final_price < PLACEHOLDER_CUTOFF).sum()),
            "n_ted_placeholder": int(merged["is_placeholder"].sum()),
        },
    }


def run_population(merged: pd.DataFrame) -> dict:
    """Komponenten- und Composite-Vergleiche fuer eine Population."""
    return {
        "n_notices": int(len(merged)),
        "components": component_comparisons(merged),
        "composites": composite_comparisons(merged),
    }


def run_populations(merged: pd.DataFrame) -> dict:
    """reliable == True: einmal alle, einmal ohne Platzhalter-Notices."""
    reliable = merged[merged["reliable"].astype(bool)].reset_index(drop=True)
    non_ph = reliable[~reliable["is_placeholder"]].reset_index(drop=True)
    return {
        "all_reliable": run_population(reliable),
        "non_placeholder": {
            "n_placeholder_removed": int(reliable["is_placeholder"].sum()),
            **run_population(non_ph),
        },
    }
