"""Tests fuer Integritaets-Indikatoren."""
import pytest
import pandas as pd
import numpy as np
from scripts.scoring.indicators import (
    compute_single_bidder,
    compute_procedure_type,
    compute_contract_amendments,
    compute_repeat_winner,
    compute_no_publication,
    compute_short_deadline,
    compute_price_anomaly,
    compute_contract_splitting,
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
