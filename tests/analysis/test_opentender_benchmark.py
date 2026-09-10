"""Tests fuer C1c — OpenTender/DIGIWHIST-Benchmark (Extraktion + Vergleich).

Synthetische Mini-Daten: OJS -> Notice-ID, Skalen-Umkehr, Tender-Auswahl je Notice,
Composite-Bildung, Platzhalter-Ingestion-Check, Join-Regeln, Extraktion eines Records.
Keine echten Parquets oder NDJSON-Dateien noetig.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from scripts.analysis.extract_opentender_de import (
    INTEGRITY_SHORT_NAMES,
    explode_notice_ids,
    extract_tender,
    has_cpv45,
    indicator_status_col,
    indicator_value_col,
    lot_mean_col,
    ojs_to_notice_id,
    parse_years,
    price_col,
)
from scripts.analysis.opentender_benchmark import (
    NOTICE_COL,
    OT_COMPOSITE_VARIANTS,
    RISK_SHORTS,
    add_risk_columns,
    binary_agreement,
    build_notice_meta,
    cohen_kappa,
    component_comparisons,
    composite_comparisons,
    join_benchmark,
    match_statistics,
    ot_composite,
    placeholder_ingestion_check,
    risk_col,
    run_populations,
    select_one_tender_per_notice,
    to_risk_scale,
    verify_scale_direction,
)

SHORTS = list(INTEGRITY_SHORT_NAMES.values())


def _indicator(type_name: str, value: float | None, status: str = "CALCULATED") -> dict:
    return {"type": type_name, "value": value, "status": status}


def _record(
    persistent_id: str = "EU_abc_1",
    award_refs: tuple[str, ...] = ("2019/S 086-205191",),
    cpv: str = "45214200",
    single_bid_value: float | None = 100.0,
    lots_bids: tuple[int | None, ...] = (2,),
    final_price: float | None = 9852.88,
) -> dict:
    """Minimaler OpenTender-Tender-Record."""
    publications = [{"sourceId": "2019/S 016-033028", "formType": "CONTRACT_NOTICE"}]
    publications += [{"sourceId": ref, "formType": "CONTRACT_AWARD"} for ref in award_refs]
    lots = [
        {
            "bidsCount": bids,
            "indicators": [
                _indicator("INTEGRITY_SINGLE_BID", 0.0 if bids == 1 else 100.0),
                _indicator("INTEGRITY_PROCEDURE_TYPE", 100.0),
            ],
        }
        for bids in lots_bids
    ]
    indicators = [
        _indicator("INTEGRITY_SINGLE_BID", single_bid_value),
        _indicator("INTEGRITY_PROCEDURE_TYPE", 100.0),
        _indicator("INTEGRITY_ADVERTISEMENT_PERIOD", 0.0),
        _indicator("INTEGRITY_CALL_FOR_TENDER_PUBLICATION", 100.0),
        _indicator("INTEGRITY_DECISION_PERIOD", 50.0),
        _indicator("INTEGRITY_MULTIPLE_VALID_BIDS", None, "INSUFFICIENT_DATA"),
        _indicator("TRANSPARENCY_VALUE_MISSING", 100.0 if final_price is not None else 0.0),
        _indicator("TRANSPARENCY_NUMBER_OF_KEY_MISSING_FIELDS", 94.12),
    ]
    record = {
        "persistentId": persistent_id,
        "tenderYear": 2019,
        "procedureType": "OPEN",
        "cpvs": [{"code": cpv, "isMain": True}, {"code": "50730000", "isMain": False}],
        "publications": publications,
        "lots": lots,
        "indicators": indicators,
    }
    if final_price is not None:
        record["finalPrice"] = {
            "netAmount": final_price,
            "currency": "EUR",
            "netAmountEur": final_price,
        }
    return record


class TestOjsToNoticeId:
    def test_strips_leading_zeros(self):
        assert ojs_to_notice_id("2019/S 001-000081") == 201981

    def test_full_number(self):
        assert ojs_to_notice_id("2019/S 086-205191") == 2019205191

    def test_without_space(self):
        assert ojs_to_notice_id("2020/S010-000050") == 202050

    def test_rejects_non_ojs(self):
        with pytest.raises(ValueError, match="Kein OJS-Format"):
            ojs_to_notice_id("00123456-2023")


class TestParseYears:
    def test_range_and_list(self):
        assert parse_years("2018-2020") == [2018, 2019, 2020]
        assert parse_years("2021,2019") == [2019, 2021]

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            parse_years(" ")


class TestExtractTender:
    def test_cpv45_detection(self):
        assert has_cpv45(_record())
        assert not has_cpv45(_record(cpv="50730000"))
        assert not has_cpv45({"cpvs": None})

    def test_publications_and_lots(self):
        row = extract_tender(
            _record(
                award_refs=("2019/S 086-205191", "2019/S 086-205191", "bad-ref"), lots_bids=(1, 3)
            ),
            source_year=2019,
        )
        assert row["notice_ids"] == [2019205191]  # Duplikat entfernt
        assert row["n_pub_contract_award"] == 3
        assert row["n_award_refs_unparsed"] == 1
        assert row["n_pub_contract_notice"] == 1
        assert row["n_lots"] == 2
        assert row["bids_count_min"] == 1
        assert row["bids_count_sum"] == 4
        # Lot-Mittel: (0 + 100) / 2
        assert row[lot_mean_col("single_bid")] == pytest.approx(50.0)
        assert row[lot_mean_col("multiple_valid_bids")] is None

    def test_indicator_and_price_columns(self):
        row = extract_tender(_record(), source_year=2019)
        assert row[indicator_value_col("single_bid")] == 100.0
        assert row[indicator_status_col("multiple_valid_bids")] == "INSUFFICIENT_DATA"
        assert row[indicator_value_col("multiple_valid_bids")] is None
        assert row[price_col("finalPrice", "netAmountEur")] == pytest.approx(9852.88)
        assert row["final_price_currency"] == "EUR"
        assert row[price_col("estimatedPrice", "netAmount")] is None

    def test_explode_creates_one_row_per_notice(self):
        rows = [
            extract_tender(_record("EU_a", ("2019/S 001-000001", "2019/S 002-000002")), 2019),
            extract_tender(_record("EU_b", ()), 2019),  # keine Award-Referenz -> entfaellt
        ]
        df = explode_notice_ids(rows)
        assert len(df) == 2
        assert df["notice_id"].tolist() == [20191, 20192]
        assert "notice_ids" not in df.columns
        assert str(df[indicator_value_col("multiple_valid_bids")].dtype) == "float64"
        assert str(df["is_awarded"].dtype) == "boolean"

    def test_explode_empty(self):
        assert explode_notice_ids([]).empty


def _ot_frame(n: int = 12, seed: int = 1) -> pd.DataFrame:
    """Explodierter OT-df (eine Zeile je Notice) mit allen Pflichtspalten."""
    rng = np.random.default_rng(seed)
    bids_min = rng.integers(1, 5, n)
    has_notice = rng.random(n) > 0.3
    proc = np.where(rng.random(n) > 0.2, "OPEN", "NEGOTIATED_WITHOUT_PUBLICATION")
    price = np.where(rng.random(n) > 0.25, rng.uniform(1e4, 1e6, n), np.nan)
    df = pd.DataFrame(
        {
            "notice_id": np.arange(1, n + 1, dtype="int64"),
            "persistent_id": [f"EU_{i}" for i in range(n)],
            "procedure_type": proc,
            "n_pub_contract_notice": has_notice.astype(int),
            "bids_count_min": bids_min.astype(float),
            "final_price_net_amount": price,
            "final_price_net_amount_eur": price,
            "digiwhist_price_net_amount_eur": price,
        }
    )
    for short in SHORTS:
        df[indicator_status_col(short)] = "CALCULATED"
    df[indicator_value_col("single_bid")] = np.where(bids_min == 1, 0.0, 100.0)
    df[indicator_value_col("procedure_type")] = np.where(proc == "OPEN", 100.0, 0.0)
    df[indicator_value_col("advertisement_period")] = 100.0
    df[indicator_value_col("call_for_tender_publication")] = np.where(has_notice, 100.0, 0.0)
    df[indicator_value_col("decision_period")] = 50.0
    df[indicator_value_col("multiple_valid_bids")] = np.nan
    df[indicator_status_col("multiple_valid_bids")] = "INSUFFICIENT_DATA"
    df[indicator_value_col("value_missing")] = np.where(np.isnan(price), 0.0, 100.0)
    df[indicator_status_col("value_missing")] = "CALCULATED"
    return df


class TestRiskScale:
    def test_inversion(self):
        values = pd.Series([100.0, 0.0, 50.0, np.nan])
        risk = to_risk_scale(values)
        assert risk.tolist()[:3] == [0.0, 1.0, 0.5]
        assert np.isnan(risk.iloc[3])

    def test_add_risk_columns_respects_status(self):
        ot = _ot_frame()
        ot.loc[0, indicator_status_col("single_bid")] = "INSUFFICIENT_DATA"
        out = add_risk_columns(ot)
        assert np.isnan(out.loc[0, risk_col("single_bid")])
        assert out[risk_col("multiple_valid_bids")].isna().all()
        assert set(risk_col(s) for s in RISK_SHORTS) <= set(out.columns)


class TestSelectOneTenderPerNotice:
    def test_prefers_more_calculated_then_persistent_id(self):
        ot = _ot_frame(3)
        dup = ot.iloc[[0]].copy()
        dup["persistent_id"] = "EU_zzz"
        dup[indicator_status_col("single_bid")] = "INSUFFICIENT_DATA"
        tie = ot.iloc[[1]].copy()
        tie["persistent_id"] = "EU_000"
        combined = pd.concat([ot, dup, tie], ignore_index=True)
        selected, stats_out = select_one_tender_per_notice(combined)
        assert len(selected) == 3
        assert selected.loc[selected[NOTICE_COL] == 1, "persistent_id"].item() == "EU_0"
        assert selected.loc[selected[NOTICE_COL] == 2, "persistent_id"].item() == "EU_000"
        assert stats_out["n_notices_multi_tender"] == 2
        assert stats_out["n_rows_dropped"] == 2
        assert "_n_calculated" not in selected.columns


class TestScaleVerification:
    def test_correct_direction_verified(self):
        ot, _ = select_one_tender_per_notice(_ot_frame(40))
        result = verify_scale_direction(ot)
        assert result["all_verified"] is True
        assert result["single_bid"]["share_value_0_bids_min_1"] == 1.0
        assert result["value_missing"]["verified_100_is_present"] is True

    def test_inverted_scale_is_reported_not_smoothed(self):
        ot, _ = select_one_tender_per_notice(_ot_frame(40))
        ot[indicator_value_col("single_bid")] = 100.0 - ot[indicator_value_col("single_bid")]
        result = verify_scale_direction(ot)
        assert result["single_bid"]["verified_100_is_no_risk"] is False
        assert result["all_verified"] is False

    def test_undecidable_when_group_missing(self):
        ot, _ = select_one_tender_per_notice(_ot_frame(20))
        ot["procedure_type"] = "OPEN"
        result = verify_scale_direction(ot)
        assert result["procedure_type"]["verified_100_is_no_risk"] is None
        assert result["n_criteria_undecidable"] == 1


def _framework_frames(
    n: int = 12, seed: int = 2
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """scores, cri, notice_meta fuer die Notice-IDs 1..n."""
    rng = np.random.default_rng(seed)
    ids = np.arange(1, n + 1, dtype="int64")
    scores = pd.DataFrame(
        {
            NOTICE_COL: ids,
            "ind_1_single_bidder": rng.uniform(0, 1, n),
            "ind_2_short_deadline": rng.uniform(0, 1, n),
            "ind_3_procedure_transparency": rng.choice([0.0, 0.3, 0.7, 1.0], n),
            "ind_4_repeat_winner": rng.uniform(0, 1, n),
            "ind_5_price_anomaly": rng.uniform(0, 1, n),
            "ind_6_contract_splitting": rng.uniform(0, 1, n),
            "ind_8_contract_amendments": rng.uniform(0, 1, n),
            "reliable": True,
        }
    )
    seven = [c for c in scores.columns if c.startswith("ind_")]
    scores["integrity_index"] = scores[seven].mean(axis=1)
    cri = pd.DataFrame(
        {
            NOTICE_COL: ids,
            "cri_single_bidder": rng.uniform(0, 1, n),
            "cri_procedure_type": rng.choice([0.0, 0.3, 0.7, 1.0], n),
            "cri_no_call": rng.choice([0.0, 1.0], n),
            "cri_decision_period": rng.uniform(0, 1, n),
        }
    )
    cri["cri_composite"] = cri[[c for c in cri.columns if c.startswith("cri_")]].mean(axis=1)
    value = rng.uniform(1e5, 1e6, n)
    value[:3] = 0.01  # Platzhalter
    value[3] = np.nan  # NULL-Bucket
    meta = pd.DataFrame(
        {
            NOTICE_COL: ids,
            "YEAR": np.where(ids <= n // 2, 2019, 2020),
            "NUMBER_OFFERS": rng.integers(1, 5, n).astype(float),
            "VALUE_EURO": value,
        }
    )
    return scores, cri, meta


class TestJoin:
    def test_inner_join_and_placeholder_mask(self):
        ot = add_risk_columns(select_one_tender_per_notice(_ot_frame(12))[0])
        scores, cri, meta = _framework_frames(12)
        scores = scores.iloc[:-2]  # 2 Notices fehlen im Framework
        merged = join_benchmark(ot, scores, cri, meta)
        assert len(merged) == 10
        assert merged["is_placeholder"].sum() == 3
        assert "process_composite_5" in merged.columns

    def test_rejects_duplicates_and_missing_columns(self):
        ot = add_risk_columns(select_one_tender_per_notice(_ot_frame(6))[0])
        scores, cri, meta = _framework_frames(6)
        with pytest.raises(ValueError, match="duplizierte"):
            join_benchmark(ot, pd.concat([scores, scores.iloc[[0]]]), cri, meta)
        with pytest.raises(ValueError, match="fehlen Spalten"):
            join_benchmark(ot, scores.drop(columns=["ind_5_price_anomaly"]), cri, meta)

    def test_build_notice_meta_first_lot_value(self):
        notices = pd.DataFrame(
            {NOTICE_COL: [1, 2], "YEAR": [2019, 2020], "NUMBER_OFFERS": [1.0, 3.0]}
        )
        dedup = pd.DataFrame({NOTICE_COL: [1, 2], "VALUE_EURO": [0.01, 5e5]})
        meta = build_notice_meta(notices, dedup)
        assert meta["VALUE_EURO"].tolist() == [0.01, 5e5]
        with pytest.raises(ValueError, match="duplizierte"):
            build_notice_meta(pd.concat([notices, notices]), dedup)


class TestMatchStatistics:
    def test_per_year_rates(self):
        ot = add_risk_columns(select_one_tender_per_notice(_ot_frame(12))[0])
        scores, cri, meta = _framework_frames(12)
        ot = ot[ot[NOTICE_COL] <= 9]  # 3 Notices (alle 2020) ungematcht
        merged = join_benchmark(ot, scores, cri, meta)
        match = match_statistics(merged, scores, meta, ot)
        by_year = {r["year"]: r for r in match["per_year"]}
        assert by_year[2019]["match_rate_reliable"] == 1.0
        assert by_year[2020]["n_matched_reliable"] == 3
        assert by_year[2020]["match_rate_reliable"] == pytest.approx(0.5)
        assert match["min_year_match_rate_reliable"] == pytest.approx(0.5)
        assert match["n_matched_total"] == 9


class TestAgreement:
    def test_kappa_perfect_and_known(self):
        a = pd.Series([True, True, False, False])
        assert cohen_kappa(a, a) == pytest.approx(1.0)
        # Beispiel: po = 0.8, pe = 0.5 -> kappa = 0.6
        x = pd.Series([1, 1, 1, 1, 1, 0, 0, 0, 0, 0]).astype(bool)
        y = pd.Series([1, 1, 1, 1, 0, 0, 0, 0, 1, 0]).astype(bool)
        assert cohen_kappa(x, y) == pytest.approx(0.6)

    def test_binary_agreement_counts_and_nan(self):
        a = pd.Series([True, False, np.nan, True], dtype="object")
        b = pd.Series([True, True, True, True], dtype="object")
        result = binary_agreement(a, b)
        assert result["n"] == 3
        assert result["both_true"] == 2
        assert result["ours_only"] == 1
        assert result["agreement"] == pytest.approx(2 / 3)


class TestComposites:
    def test_ot_composite_mean_skipna(self):
        ot = add_risk_columns(select_one_tender_per_notice(_ot_frame(5))[0])
        comp = ot_composite(ot, OT_COMPOSITE_VARIANTS["ot_integrity_core4"])
        expected = ot[[risk_col(s) for s in OT_COMPOSITE_VARIANTS["ot_integrity_core4"]]].mean(
            axis=1
        )
        pd.testing.assert_series_equal(comp, expected)
        # all6: multiple_valid_bids komplett NaN -> faellt heraus, Ergebnis bleibt endlich
        assert ot_composite(ot, OT_COMPOSITE_VARIANTS["ot_integrity_all6"]).notna().all()

    def test_composite_comparisons_shape(self):
        ot = add_risk_columns(select_one_tender_per_notice(_ot_frame(30))[0])
        scores, cri, meta = _framework_frames(30)
        merged = join_benchmark(ot, scores, cri, meta)
        rows = composite_comparisons(merged)
        assert len(rows) == 6
        assert {r["our_composite"] for r in rows} == {
            "cri_composite_4",
            "process_composite_5",
            "integrity_index_7",
        }
        assert all(r["n_pairs"] == 30 for r in rows)
        core = [r for r in rows if r["ot_composite"] == "ot_integrity_core4"][0]
        assert core["ot_components_n_calculated"]["single_bid"] == 30

    def test_component_comparisons_and_populations(self):
        ot = add_risk_columns(select_one_tender_per_notice(_ot_frame(30))[0])
        scores, cri, meta = _framework_frames(30)
        scores.loc[:1, "reliable"] = False
        merged = join_benchmark(ot, scores, cri, meta)
        comp = component_comparisons(merged)
        assert len(comp["spearman"]) == 6
        assert len(comp["binary"]) == 3
        unmatched = {r["ot_indicator"]: r for r in comp["unmatched"]}
        assert unmatched["INTEGRITY_MULTIPLE_VALID_BIDS"]["n_calculated"] == 0
        pops = run_populations(merged)
        assert pops["all_reliable"]["n_notices"] == 28
        assert pops["non_placeholder"]["n_placeholder_removed"] == 1  # IDs 1,2 unreliable
        assert pops["non_placeholder"]["n_notices"] == 27


class TestPlaceholderIngestion:
    def test_groups_and_shares(self):
        ot = add_risk_columns(select_one_tender_per_notice(_ot_frame(12))[0])
        scores, cri, meta = _framework_frames(12)
        merged = join_benchmark(ot, scores, cri, meta)
        # Platzhalter-Notices 1..3: OT-finalPrice leer (1, 2) bzw. Scheinwert uebernommen (3)
        merged.loc[merged[NOTICE_COL].isin([1, 2]), "final_price_net_amount"] = np.nan
        merged.loc[merged[NOTICE_COL] == 3, "final_price_net_amount"] = 0.01
        merged.loc[merged[NOTICE_COL] == 3, "VALUE_EURO"] = 0.01
        result = placeholder_ingestion_check(merged)
        ph = result["groups"]["placeholder"]
        assert ph["n"] == 3
        assert ph["share_final_price_null"] == pytest.approx(2 / 3)
        assert ph["share_final_price_equals_ted_value"] == pytest.approx(1.0)
        assert ph["final_price_net_amount"]["share_lt_100"] == pytest.approx(1.0)
        assert result["groups"]["null"]["n"] == 1
        assert result["groups"]["regular"]["n"] == 8
        assert result["overall"]["n_final_price_lt_100"] == 1
        assert result["overall"]["n_ted_placeholder"] == 3
