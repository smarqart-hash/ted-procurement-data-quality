"""Tests fuer Integritaets-Indikatoren."""
import pytest
import pandas as pd
import numpy as np
from scripts.scoring.indicators import (
    assign_temporal_cohort,
    compute_single_bidder,
    compute_procedure_type,
    compute_contract_amendments,
    compute_repeat_winner,
    compute_no_publication,
    compute_short_deadline,
    compute_price_anomaly,
    compute_contract_splitting,
    compute_procedure_transparency,
)


class TestSingleBidder:
    """Indikator 1: Einzelbieter mit CPV-Normalisierung."""

    def test_single_bid_higher_than_multi(self):
        df = pd.DataFrame({
            "NUMBER_OFFERS": [1, 1, 5, 5, 3],
            "CPV": [45210000, 45210000, 45210000, 45210000, 45210000],
        })
        scores = compute_single_bidder(df)
        # Single-Bidder Records sollten hoeher scoren
        assert scores.iloc[0] > scores.iloc[2]

    def test_null_offers_returns_nan(self):
        df = pd.DataFrame({
            "NUMBER_OFFERS": [None, 1, 3],
            "CPV": [45210000, 45210000, 45210000],
        })
        scores = compute_single_bidder(df)
        assert pd.isna(scores.iloc[0])

    def test_score_range_0_to_1(self):
        rng = np.random.default_rng(42)
        df = pd.DataFrame({
            "NUMBER_OFFERS": rng.choice([1, 2, 3, 5, 8], size=200),
            "CPV": [45210000] * 100 + [45233120] * 100,
        })
        scores = compute_single_bidder(df).dropna()
        assert (scores >= 0).all()
        assert (scores <= 1).all()


class TestProcedureType:
    """Indikator 3: Verfahrenswechsel (abgestuft)."""

    def test_open_scores_zero(self):
        df = pd.DataFrame({"TOP_TYPE": ["OPE"]})
        scores = compute_procedure_type(df)
        assert scores.iloc[0] == 0.0

    def test_award_without_pub_scores_one(self):
        df = pd.DataFrame({"TOP_TYPE": ["AWP"]})
        scores = compute_procedure_type(df)
        assert scores.iloc[0] == 1.0

    def test_negotiated_with_notice_mid_score(self):
        df = pd.DataFrame({"TOP_TYPE": ["NIC"]})
        scores = compute_procedure_type(df)
        assert 0.3 <= scores.iloc[0] <= 0.7

    def test_null_type_returns_nan(self):
        df = pd.DataFrame({"TOP_TYPE": [None]})
        scores = compute_procedure_type(df)
        assert pd.isna(scores.iloc[0])


class TestContractAmendments:
    """Indikator 8: Vertragsnachtraege (Buyer-basiert)."""

    def test_buyer_with_modifications_scores_higher(self):
        # Buyer A: 2 CANs + 2 Mods (hohe Rate)
        # Buyer B: 2 CANs + 0 Mods (keine Rate)
        df = pd.DataFrame({
            "ID_NOTICE_CAN": [100, 101, 900, 901, 200, 201],
            "ID_TYPE": [3, 3, 6, 6, 3, 3],
            "CAE_NAME": ["Buyer A", "Buyer A", "Buyer A", "Buyer A", "Buyer B", "Buyer B"],
        })
        scores = compute_contract_amendments(df)
        buyer_a_score = scores.loc[scores["ID_NOTICE_CAN"] == 100, "score"].iloc[0]
        buyer_b_score = scores.loc[scores["ID_NOTICE_CAN"] == 200, "score"].iloc[0]
        assert buyer_a_score > buyer_b_score

    def test_no_modifications_all_zero(self):
        df = pd.DataFrame({
            "ID_NOTICE_CAN": [100, 200, 300],
            "ID_TYPE": [3, 3, 3],
            "CAE_NAME": ["A", "B", "C"],
        })
        scores = compute_contract_amendments(df)
        assert (scores["score"] == 0).all()


class TestRepeatWinner:
    """Indikator 4: Wiederholter Zuschlag."""

    def test_repeated_pair_scores_higher(self):
        df = pd.DataFrame({
            "CAE_NAME": ["Stadt A", "Stadt A", "Stadt A", "Stadt B"],
            "WIN_NAME": ["Firma X", "Firma X", "Firma Y", "Firma Z"],
            "CPV": [45210000, 45210000, 45210000, 45210000],
        })
        scores = compute_repeat_winner(df)
        # Stadt A + Firma X (2x) sollte hoeher scoren als einmalige Paare
        idx_repeat = (df["CAE_NAME"] == "Stadt A") & (df["WIN_NAME"] == "Firma X")
        idx_single = (df["CAE_NAME"] == "Stadt B") & (df["WIN_NAME"] == "Firma Z")
        assert scores[idx_repeat].iloc[0] > scores[idx_single].iloc[0]

    def test_null_winner_returns_nan(self):
        df = pd.DataFrame({
            "CAE_NAME": ["Stadt A"],
            "WIN_NAME": [None],
            "CPV": [45210000],
        })
        scores = compute_repeat_winner(df)
        assert pd.isna(scores.iloc[0])

    def test_score_range_0_to_1(self):
        rng = np.random.default_rng(42)
        n = 200
        df = pd.DataFrame({
            "CAE_NAME": rng.choice(["A", "B", "C"], size=n),
            "WIN_NAME": rng.choice(["X", "Y", "Z", None], size=n),
            "CPV": [45210000] * n,
        })
        scores = compute_repeat_winner(df).dropna()
        assert (scores >= 0).all()
        assert (scores <= 1).all()


class TestNoPublication:
    """Indikator 7: Keine Bekanntmachung (Proxy: NOC/AWP)."""

    def test_awp_scores_one(self):
        df = pd.DataFrame({"TOP_TYPE": ["AWP"]})
        scores = compute_no_publication(df)
        assert scores.iloc[0] == 1.0

    def test_noc_scores_one(self):
        df = pd.DataFrame({"TOP_TYPE": ["NOC"]})
        scores = compute_no_publication(df)
        assert scores.iloc[0] == 1.0

    def test_open_scores_zero(self):
        df = pd.DataFrame({"TOP_TYPE": ["OPE"]})
        scores = compute_no_publication(df)
        assert scores.iloc[0] == 0.0

    def test_null_returns_nan(self):
        df = pd.DataFrame({"TOP_TYPE": [None]})
        scores = compute_no_publication(df)
        assert pd.isna(scores.iloc[0])


class TestShortDeadline:
    """Indikator 2: Auffaellig kurze Vergabedauer."""

    def test_very_short_duration_scores_high(self):
        # Braucht >= 10 Records gesamt und >= 5 pro CPV+Verfahrensart-Gruppe
        df = pd.DataFrame({
            "DT_DISPATCH": [
                "01/06/20", "01/06/20", "01/06/20", "01/06/20", "01/06/20",
                "01/06/20", "01/06/20", "01/06/20", "01/06/20", "01/06/20",
                "01/06/20", "01/06/20",
            ],
            "DT_AWARD": [
                "01/06/20", "15/06/20", "01/07/20", "01/08/20", "01/09/20",
                "01/10/20", "01/11/20", "01/12/20", "01/03/21", "01/06/21",
                "01/06/22", "01/06/23",
            ],
            "CPV": [45210000] * 12,
            "TOP_TYPE": ["OPE"] * 12,
        })
        scores = compute_short_deadline(df)
        valid = scores.dropna()
        assert len(valid) >= 5
        # Kuerzeste Dauer (0 Tage) sollte am hoechsten scoren
        assert scores.iloc[0] > scores.iloc[-1]

    def test_null_award_returns_nan(self):
        df = pd.DataFrame({
            "DT_DISPATCH": ["01/06/20"],
            "DT_AWARD": [None],
            "CPV": [45210000],
            "TOP_TYPE": ["OPE"],
        })
        scores = compute_short_deadline(df)
        assert pd.isna(scores.iloc[0])


class TestPriceAnomaly:
    """Indikator 5: Intra-CPV-Wertvergleich."""

    def test_extreme_value_scores_high(self):
        values = [1e6] * 20 + [100e6]  # 20 normale + 1 Ausreisser
        df = pd.DataFrame({
            "VALUE_EURO": values,
            "CPV": [45210000] * 21,
            "YEAR": [2020] * 21,
        })
        scores = compute_price_anomaly(df)
        # Ausreisser (letzter) sollte am hoechsten scoren
        assert scores.iloc[-1] > scores.iloc[0]

    def test_null_value_returns_nan(self):
        df = pd.DataFrame({
            "VALUE_EURO": [None, 1e6, 2e6],
            "CPV": [45210000] * 3,
            "YEAR": [2020] * 3,
        })
        scores = compute_price_anomaly(df)
        assert pd.isna(scores.iloc[0])

    def test_small_group_returns_nan(self):
        """CPV-Gruppen mit <10 Records geben NaN zurueck."""
        df = pd.DataFrame({
            "VALUE_EURO": [1e6, 2e6, 3e6],
            "CPV": [45210000, 45210000, 45210000],
            "YEAR": [2020, 2020, 2020],
        })
        scores = compute_price_anomaly(df)
        assert scores.isna().all()  # Zu kleine Gruppe

    def test_placeholder_values_return_nan(self):
        """VALUE_EURO < min_value_eur (100) wird als NaN behandelt."""
        values = [0.01] * 5 + [1e6] * 20  # 5 Platzhalter + 20 normale
        df = pd.DataFrame({
            "VALUE_EURO": values,
            "CPV": [45210000] * 25,
            "YEAR": [2020] * 25,
        })
        scores = compute_price_anomaly(df, min_value_eur=100)
        # Platzhalter (0.01) muessen NaN sein
        assert scores.iloc[:5].isna().all()
        # Normale Werte duerfen Score haben
        assert scores.iloc[5:].notna().any()

    def test_default_min_value_is_zero(self):
        """Ohne min_value_eur: altes Verhalten (keine Filterung)."""
        values = [0.01] * 5 + [1e6] * 20
        df = pd.DataFrame({
            "VALUE_EURO": values,
            "CPV": [45210000] * 25,
            "YEAR": [2020] * 25,
        })
        scores = compute_price_anomaly(df)  # Kein min_value_eur
        # Platzhalter werden NICHT gefiltert (Rueckwaertskompatibilitaet)
        assert scores.iloc[:5].notna().any()


class TestProcedureTransparency:
    """Kombinierter Indikator: max(Verfahrenstyp, Keine Bekanntmachung)."""

    def test_open_procedure_scores_zero(self):
        df = pd.DataFrame({"TOP_TYPE": ["OPE"]})
        scores = compute_procedure_transparency(df)
        assert scores.iloc[0] == 0.0

    def test_noc_takes_max(self):
        """NOC: Ind3=0.8, Ind7=1.0 → max=1.0."""
        df = pd.DataFrame({"TOP_TYPE": ["NOC"]})
        scores = compute_procedure_transparency(df)
        assert scores.iloc[0] == 1.0

    def test_awp_scores_one(self):
        df = pd.DataFrame({"TOP_TYPE": ["AWP"]})
        scores = compute_procedure_transparency(df)
        assert scores.iloc[0] == 1.0

    def test_nic_takes_procedure_score(self):
        """NIC: Ind3=0.5, Ind7=0.0 → max=0.5."""
        df = pd.DataFrame({"TOP_TYPE": ["NIC"]})
        scores = compute_procedure_transparency(df)
        assert scores.iloc[0] == 0.5

    def test_restricted_takes_procedure_score(self):
        """RES: Ind3=0.3, Ind7=0.0 → max=0.3."""
        df = pd.DataFrame({"TOP_TYPE": ["RES"]})
        scores = compute_procedure_transparency(df)
        assert scores.iloc[0] == 0.3

    def test_null_returns_nan(self):
        df = pd.DataFrame({"TOP_TYPE": [None]})
        scores = compute_procedure_transparency(df)
        assert pd.isna(scores.iloc[0])


class TestContractSplitting:
    """Indikator 6: Auftragssplitting."""

    def test_cluster_near_threshold_scores_high(self):
        # 3 Vergaben vom gleichen Buyer, gleiche CPV, innerhalb 30 Tagen
        # Summe nahe am Schwellenwert
        df = pd.DataFrame({
            "CAE_NAME": ["Stadt A"] * 3 + ["Stadt B"],
            "CPV": [45210000] * 4,
            "VALUE_EURO": [1.7e6, 1.7e6, 1.8e6, 5e6],  # Summe ~5.2M nahe 5.35M
            "DT_DISPATCH": ["01/06/20", "15/06/20", "25/06/20", "01/01/20"],
            "YEAR": [2020] * 4,
        })
        scores = compute_contract_splitting(df)
        # Stadt A Cluster sollte hoeher scoren (nahe Schwellenwert)
        stadt_a_scores = scores[df["CAE_NAME"] == "Stadt A"]
        stadt_b_scores = scores[df["CAE_NAME"] == "Stadt B"]
        assert stadt_a_scores.max() >= stadt_b_scores.max()

    def test_score_range_0_to_1(self):
        rng = np.random.default_rng(42)
        n = 100
        df = pd.DataFrame({
            "CAE_NAME": rng.choice(["A", "B", "C"], size=n),
            "CPV": [45210000] * n,
            "VALUE_EURO": rng.uniform(1e5, 5e6, size=n),
            "DT_DISPATCH": pd.date_range(
                "2020-01-01", periods=n, freq="3D"
            ).strftime("%d/%m/%y"),
            "YEAR": [2020] * n,
        })
        scores = compute_contract_splitting(df).dropna()
        assert (scores >= 0).all()
        assert (scores <= 1).all()

    def test_placeholder_values_excluded_from_clusters(self):
        """VALUE_EURO < min_value_eur wird aus Cluster-Berechnung ausgeschlossen."""
        df = pd.DataFrame({
            "CAE_NAME": ["Stadt A"] * 4,
            "CPV": [45210000] * 4,
            "VALUE_EURO": [0.01, 1.7e6, 1.7e6, 1.8e6],
            "DT_DISPATCH": ["01/06/20", "01/06/20", "15/06/20", "25/06/20"],
            "YEAR": [2020] * 4,
        })
        scores = compute_contract_splitting(df, min_value_eur=100)
        # Platzhalter-Record sollte Score 0 haben
        assert scores.iloc[0] == 0.0


class TestTemporalCohort:
    """Zuordnung von Halbjahres-Kohorten."""

    def test_same_month_same_cohort(self):
        dates = pd.to_datetime(["2020-06-01", "2020-06-15"])
        cohorts = assign_temporal_cohort(dates)
        assert cohorts.iloc[0] == cohorts.iloc[1]

    def test_twelve_months_apart_different_cohort(self):
        dates = pd.to_datetime(["2020-01-01", "2021-02-01"])
        cohorts = assign_temporal_cohort(dates)
        assert cohorts.iloc[0] != cohorts.iloc[1]

    def test_covid_flag(self):
        dates = pd.to_datetime(["2019-12-01", "2020-06-01", "2022-01-01"])
        _, covid_flags = assign_temporal_cohort(dates, return_covid=True)
        assert not covid_flags.iloc[0]  # Pre-COVID
        assert covid_flags.iloc[1]  # COVID
        assert not covid_flags.iloc[2]  # Post-COVID

    def test_nat_returns_nan_cohort(self):
        dates = pd.to_datetime(["2020-06-01", pd.NaT])
        cohorts = assign_temporal_cohort(dates)
        assert pd.notna(cohorts.iloc[0])
        assert pd.isna(cohorts.iloc[1])


class TestSingleBidderTemporal:
    """Ind 1 mit Temporal-Baseline."""

    def test_temporal_normalization_changes_scores(self):
        """Scores sollten sich aendern wenn temporal normalisiert wird."""
        rng = np.random.default_rng(42)
        n = 200
        # 2020: viele Einzelbieter (COVID), 2022: wenige
        offers_2020 = rng.choice([1, 1, 1, 2, 3], size=n // 2)
        offers_2022 = rng.choice([1, 3, 5, 7, 10], size=n // 2)
        df = pd.DataFrame({
            "NUMBER_OFFERS": np.concatenate([offers_2020, offers_2022]),
            "CPV": [45210000] * n,
            "DT_DISPATCH": (
                ["01/06/20"] * (n // 2) + ["01/06/22"] * (n // 2)
            ),
        })
        scores_static = compute_single_bidder(df)
        scores_temporal = compute_single_bidder(df, use_temporal=True)
        # Scores sollten sich unterscheiden (temporal normalisierung)
        assert not np.allclose(
            scores_static.dropna().values,
            scores_temporal.dropna().values,
            rtol=0.01,
        )


class TestValueFilterRegression:
    """Sicherstellung: Filter betrifft NUR Ind 5 und 6."""

    def test_ind1_unaffected_by_placeholder(self):
        """Ind 1 (Single Bidder) nutzt kein VALUE_EURO — unveraendert."""
        df = pd.DataFrame({
            "NUMBER_OFFERS": [1, 1, 5, 5, 3],
            "CPV": [45210000] * 5,
            "VALUE_EURO": [0.01, 0.01, 1e6, 1e6, 1e6],
        })
        scores = compute_single_bidder(df)
        assert scores.iloc[0] > scores.iloc[2]

    def test_ind3_unaffected_by_placeholder(self):
        """Ind 3 (Verfahrenstransparenz) nutzt kein VALUE_EURO."""
        df = pd.DataFrame({"TOP_TYPE": ["OPE", "AWP", "NOC"]})
        scores = compute_procedure_transparency(df)
        assert scores.iloc[0] == 0.0
        assert scores.iloc[1] == 1.0

    def test_ind5_old_behavior_preserved(self):
        """Ohne min_value_eur: exakt gleiches Verhalten wie v1.1."""
        values = [0.01] * 5 + [1e6] * 20
        df = pd.DataFrame({
            "VALUE_EURO": values,
            "CPV": [45210000] * 25,
            "YEAR": [2020] * 25,
        })
        scores_default = compute_price_anomaly(df)
        scores_zero = compute_price_anomaly(df, min_value_eur=0.0)
        pd.testing.assert_series_equal(scores_default, scores_zero)

    def test_cpv_group_cascade_to_nan(self):
        """CPV-Gruppe faellt nach Filter unter 10 → alle NaN.

        Edge Case (Adversarial Review M-2): Wenn Platzhalter-Ausschluss
        eine CPV-Gruppe unter min_group_size (10) bringt, bekommen ALLE
        Records dieser Gruppe NaN — auch die mit VALUE_EURO >= 100.
        """
        values = [0.01] * 5 + [1e6] * 7
        df = pd.DataFrame({
            "VALUE_EURO": values,
            "CPV": [45210000] * 12,
            "YEAR": [2020] * 12,
        })
        scores = compute_price_anomaly(df, min_value_eur=100)
        # Platzhalter: NaN (gefiltert)
        assert scores.iloc[:5].isna().all()
        # Echte Werte: AUCH NaN (Gruppe < 10 nach Filter)
        assert scores.iloc[5:].isna().all()

    def test_ind6_filter_proves_exclusion_in_cluster(self):
        """Platzhalter-Record IN einem Splitting-Cluster wird ausgeschlossen.

        Fix fuer Adversarial Review L-2: Beweist dass der Filter wirkt,
        nicht nur der Default (0.0).
        """
        df = pd.DataFrame({
            "CAE_NAME": ["Stadt A"] * 5,
            "CPV": [45210000] * 5,
            "VALUE_EURO": [0.01, 1.7e6, 1.7e6, 1.8e6, 0.01],
            "DT_DISPATCH": ["01/06/20", "05/06/20", "15/06/20", "25/06/20", "28/06/20"],
            "YEAR": [2020] * 5,
        })
        scores_filtered = compute_contract_splitting(df, min_value_eur=100)
        # Platzhalter-Records (Index 0, 4) muessen Score 0.0 haben
        assert scores_filtered.iloc[0] == 0.0
        assert scores_filtered.iloc[4] == 0.0
        # Mindestens 1 echter Record muss berechenbar sein
        assert (scores_filtered.iloc[1:4] >= 0.0).all()
