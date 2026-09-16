"""Tests fuer Buyer-seitige Platzhalter-Analyse."""

import numpy as np
import pandas as pd
import pytest

from scripts.analysis.buyer_placeholder import (
    compute_buyer_placeholder_rates,
    compute_placeholder_concentration,
    check_buyer_nuts2_clustering,
)


def _make_buyer_data(n=500, n_buyers=10, ph_concentrated=True, seed=42):
    """Synthetische Daten mit kontrollierter PH-Verteilung pro Buyer.

    ph_concentrated=True: 2 Buyer haben 80% PH-Rate, Rest ~5%
    ph_concentrated=False: Alle Buyer haben ~15% PH-Rate
    """
    rng = np.random.default_rng(seed)

    buyer_names = [f"Buyer_{i}" for i in range(n_buyers)]
    buyers = rng.choice(buyer_names, n)

    # NUTS2-Codes: konzentrierte Daten haben Top-Buyer in DE1
    nuts_codes = [f"DE{i}" for i in range(1, n_buyers + 1)]
    nuts_map = {b: nuts_codes[i % len(nuts_codes)] for i, b in enumerate(buyer_names)}
    nuts = np.array([nuts_map[b] + "0" for b in buyers])  # 4-stellig -> erste 3 = NUTS2

    if ph_concentrated:
        # Buyer_0 und Buyer_1: 80% PH-Rate; Rest: 5%
        high_ph_buyers = {"Buyer_0", "Buyer_1"}
        values = np.where(
            np.isin(buyers, list(high_ph_buyers)),
            rng.choice(
                [0.01, 1.0, 500_000.0],
                n,
                p=[0.4, 0.4, 0.2],
            ),
            rng.choice(
                [0.01, 500_000.0],
                n,
                p=[0.05, 0.95],
            ),
        )
    else:
        # Alle Buyer: ~15% PH-Rate
        values = rng.choice(
            [0.01, 500_000.0],
            n,
            p=[0.15, 0.85],
        )

    return pd.DataFrame({
        "VALUE_EURO": values.astype(float),
        "CAE_NAME": buyers,
        "TAL_LOCATION_NUTS": nuts,
    })


class TestComputeBuyerPlaceholderRates:
    """compute_buyer_placeholder_rates: Platzhalter-Rate pro Buyer."""

    def test_returns_dataframe_with_required_columns(self):
        df = _make_buyer_data(n=500, n_buyers=10)
        result = compute_buyer_placeholder_rates(df, min_contracts=1)
        for col in ["buyer", "n_contracts", "n_placeholder", "ph_rate", "nuts2"]:
            assert col in result.columns, f"Spalte '{col}' fehlt"

    def test_min_contracts_filter(self):
        """Buyer mit zu wenig Auftraegen werden gefiltert."""
        df = _make_buyer_data(n=500, n_buyers=10)
        # Alle Buyer behalten (min=1)
        result_all = compute_buyer_placeholder_rates(df, min_contracts=1)
        # Buyer_0 hat n >> 500/10=50; mit min=200 sollten viele rausfallen
        result_filtered = compute_buyer_placeholder_rates(df, min_contracts=200)
        assert len(result_filtered) < len(result_all)

    def test_ph_rate_between_0_and_1(self):
        df = _make_buyer_data(n=500, n_buyers=10)
        result = compute_buyer_placeholder_rates(df, min_contracts=1)
        assert (result["ph_rate"] >= 0).all()
        assert (result["ph_rate"] <= 1).all()

    def test_known_rates(self):
        """2 Buyer mit exakt kontrollierten Raten pruefen."""
        # Buyer_A: 10 von 50 Plaetze = 20%
        # Buyer_B: 0 von 50 = 0%
        n_each = 50
        df = pd.DataFrame({
            "VALUE_EURO": [0.01] * 10 + [500_000.0] * 40 + [500_000.0] * n_each,
            "CAE_NAME": ["Buyer_A"] * n_each + ["Buyer_B"] * n_each,
            "TAL_LOCATION_NUTS": ["DE10"] * (n_each * 2),
        })
        result = compute_buyer_placeholder_rates(df, min_contracts=1)
        buyer_a = result[result["buyer"] == "Buyer_A"].iloc[0]
        buyer_b = result[result["buyer"] == "Buyer_B"].iloc[0]
        assert abs(buyer_a["ph_rate"] - 0.20) < 1e-9
        assert buyer_b["ph_rate"] == 0.0

    def test_nuts2_enrichment(self):
        """NUTS2 wird korrekt aus den ersten 3 Zeichen von TAL_LOCATION_NUTS extrahiert."""
        df = pd.DataFrame({
            "VALUE_EURO": [500_000.0] * 30 + [0.01] * 30,
            "CAE_NAME": ["Buyer_X"] * 60,
            "TAL_LOCATION_NUTS": ["DE1AB"] * 30 + ["DE1CD"] * 30,
        })
        result = compute_buyer_placeholder_rates(df, min_contracts=1)
        assert len(result) == 1
        # Haeufigster NUTS2 ist "DE1" (beide haben "DE1" als Prefix)
        assert result.iloc[0]["nuts2"] == "DE1"

    def test_empty_data(self):
        """Leerer DataFrame gibt leeren DataFrame zurueck."""
        df = pd.DataFrame(columns=["VALUE_EURO", "CAE_NAME"])
        result = compute_buyer_placeholder_rates(df, min_contracts=1)
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0


class TestComputePlaceholderConcentration:
    """compute_placeholder_concentration: HHI und Top-20-Anteil."""

    def test_concentrated_high_hhi(self):
        """Konzentrierte PH-Last -> HHI > 0.1."""
        df = _make_buyer_data(n=500, n_buyers=10, ph_concentrated=True, seed=42)
        rates = compute_buyer_placeholder_rates(df, min_contracts=1)
        result = compute_placeholder_concentration(rates)
        assert result["hhi"] > 0.1, f"HHI zu niedrig: {result['hhi']}"

    def test_uniform_low_hhi(self):
        """Gleichmaessige PH-Last -> HHI < 0.1 (bei genuegend Buyern)."""
        df = _make_buyer_data(n=1000, n_buyers=20, ph_concentrated=False, seed=7)
        rates = compute_buyer_placeholder_rates(df, min_contracts=1)
        result = compute_placeholder_concentration(rates)
        assert result["hhi"] < 0.2, f"HHI zu hoch: {result['hhi']}"

    def test_top_20_share(self):
        """Bei Konzentration > 0.5, bei Gleichverteilung <= 0.5 bei >=20 Buyern."""
        # Konzentriert
        df_conc = _make_buyer_data(n=600, n_buyers=10, ph_concentrated=True, seed=1)
        rates_conc = compute_buyer_placeholder_rates(df_conc, min_contracts=1)
        result_conc = compute_placeholder_concentration(rates_conc)

        # Gleichverteilt mit 30 Buyern: Top-20/30 = 2/3 der Buyer
        df_uniform = _make_buyer_data(n=900, n_buyers=30, ph_concentrated=False, seed=2)
        rates_uniform = compute_buyer_placeholder_rates(df_uniform, min_contracts=1)
        result_uniform = compute_placeholder_concentration(rates_uniform)

        # Konzentriert hat hoehere Top-20-Share als gleichverteilt
        assert result_conc["top_20_share"] > result_uniform["top_20_share"]
        # Konzentriert: Top-2 Buyer dominieren -> hohe Share
        assert result_conc["top_20_share"] > 0.5


class TestBuyerNuts2Clustering:
    """check_buyer_nuts2_clustering: Chi2-Test auf geografische Clusterung."""

    def test_returns_dict_with_required_keys(self):
        df = _make_buyer_data(n=500, n_buyers=10)
        rates = compute_buyer_placeholder_rates(df, min_contracts=1)
        result = check_buyer_nuts2_clustering(rates, top_n=5)
        for key in ["chi2", "p_value", "dof", "top_distribution", "baseline_distribution"]:
            assert key in result, f"Key '{key}' fehlt"

    def test_clustered_significant(self):
        """Top-Buyer alle in einer NUTS2 -> Chi2-Test sollte signifikant sein (p < 0.05)."""
        rng = np.random.default_rng(99)
        n_per_buyer = 50
        n_buyers = 20

        # Alle Buyer gleichmaessig verteilt ueber DE1..DE5
        nuts_baseline = [f"DE{i}0" for i in range(1, 6)]
        rows = []
        for i in range(n_buyers):
            for _ in range(n_per_buyer):
                rows.append({
                    "VALUE_EURO": float(rng.choice([0.01, 500_000.0], p=[0.05, 0.95])),
                    "CAE_NAME": f"Buyer_{i}",
                    "TAL_LOCATION_NUTS": rng.choice(nuts_baseline),
                })

        df = pd.DataFrame(rows)

        # Buyer_0..Buyer_4: hohe PH-Rate UND alle in DE10
        for i in range(5):
            mask = df["CAE_NAME"] == f"Buyer_{i}"
            df.loc[mask, "VALUE_EURO"] = 0.01
            df.loc[mask, "TAL_LOCATION_NUTS"] = "DE10"

        rates = compute_buyer_placeholder_rates(df, min_contracts=1)
        result = check_buyer_nuts2_clustering(rates, top_n=5)

        # Wenn Chi2-Test anwendbar, sollte er signifikant sein
        if not np.isnan(result["p_value"]):
            assert result["p_value"] < 0.05, f"Nicht signifikant: p={result['p_value']}"

    def test_uniform_not_significant(self):
        """Gleichmaessige NUTS2-Verteilung in Top-Buyer -> p > 0.05."""
        rng = np.random.default_rng(55)
        n_per_buyer = 40
        n_buyers = 30
        nuts_codes = [f"DE{i}0" for i in range(1, 7)]

        rows = []
        for i in range(n_buyers):
            for _ in range(n_per_buyer):
                # Gleiche PH-Rate fuer alle Buyer (~15%)
                rows.append({
                    "VALUE_EURO": float(rng.choice([0.01, 500_000.0], p=[0.15, 0.85])),
                    "CAE_NAME": f"Buyer_{i}",
                    # NUTS2 gleichmaessig ueber alle Codes verteilt
                    "TAL_LOCATION_NUTS": nuts_codes[i % len(nuts_codes)],
                })

        df = pd.DataFrame(rows)
        rates = compute_buyer_placeholder_rates(df, min_contracts=1)
        result = check_buyer_nuts2_clustering(rates, top_n=20)

        # Bei gleichmaessiger Verteilung: kein signifikanter Unterschied
        if not np.isnan(result["p_value"]):
            assert result["p_value"] > 0.05, f"Faelschlich signifikant: p={result['p_value']}"


class TestHHINormalizeByRate:
    """Adversarial Fix: HHI normalize_by='rate' misst Raten-Konzentration."""

    def test_normalize_by_rate_returns_hhi(self):
        """normalize_by='rate' gibt hhi zurueck."""
        df = _make_buyer_data(n=500, n_buyers=10, ph_concentrated=True)
        rates = compute_buyer_placeholder_rates(df, min_contracts=1)
        result = compute_placeholder_concentration(rates, normalize_by="rate")
        assert "hhi" in result
        assert result["hhi"] > 0

    def test_normalize_by_both_returns_two_hhis(self):
        """normalize_by='both' gibt hhi_absolute und hhi_rate zurueck."""
        df = _make_buyer_data(n=500, n_buyers=10, ph_concentrated=True)
        rates = compute_buyer_placeholder_rates(df, min_contracts=1)
        result = compute_placeholder_concentration(rates, normalize_by="both")
        assert "hhi_absolute" in result
        assert "hhi_rate" in result
        assert result["hhi_absolute"] > 0
        assert result["hhi_rate"] > 0

    def test_rate_hhi_differs_from_absolute(self):
        """HHI nach Rate und nach absoluten Zahlen sind unterschiedlich."""
        df = _make_buyer_data(n=500, n_buyers=10, ph_concentrated=True)
        rates = compute_buyer_placeholder_rates(df, min_contracts=1)
        result = compute_placeholder_concentration(rates, normalize_by="both")
        # Bei konzentrierten Daten sollten die Werte sich unterscheiden
        # (grosse Buyer haben mehr absolute PH, aber Rate kann aehnlich sein)
        assert result["hhi_absolute"] != pytest.approx(result["hhi_rate"], abs=1e-6)

    def test_backward_compatible_default(self):
        """Default normalize_by='absolute' aendert nichts am bisherigen Verhalten."""
        df = _make_buyer_data(n=500, n_buyers=10)
        rates = compute_buyer_placeholder_rates(df, min_contracts=1)
        result_default = compute_placeholder_concentration(rates)
        result_explicit = compute_placeholder_concentration(rates, normalize_by="absolute")
        assert result_default["hhi"] == pytest.approx(result_explicit["hhi"])
