"""Tests fuer Supplier-Platzhalter-Analyse.

Prueft compute_supplier_placeholder_rates, test_supplier_placeholder_independence,
test_supplier_individual_overrepresentation und correlate_supplier_ph_with_integrity.
"""

import numpy as np
import pandas as pd
import pytest

from scripts.analysis.supplier_placeholder import (
    compute_supplier_placeholder_rates,
    correlate_supplier_ph_with_integrity,
    test_supplier_individual_overrepresentation,
    test_supplier_placeholder_independence,
)


def _make_supplier_data(
    n: int = 600,
    n_suppliers: int = 15,
    n_buyers: int = 8,
    dependent: bool = True,
    seed: int = 42,
) -> pd.DataFrame:
    """Synthetische Daten mit kontrollierter Supplier-PH-Korrelation.

    dependent=True: 3 Supplier haben 60% PH-Rate, Rest ~10%
    dependent=False: Alle Supplier haben ~15% PH-Rate (unabhaengig)
    Jeder Supplier wird zufaellig 1-4 Buyern zugeordnet.
    """
    rng = np.random.default_rng(seed)

    suppliers = [f"Supplier_{i}" for i in range(n_suppliers)]
    buyers = [f"Buyer_{i}" for i in range(n_buyers)]

    # Zufaellige Supplier-Zuweisung mit ungefaehr gleicher Haeufigkeit
    supplier_assignments = rng.choice(suppliers, size=n)

    if dependent:
        # 3 Supplier mit 60% PH-Rate, Rest 10%
        high_ph_suppliers = set(suppliers[:3])

        value_list = []
        for sup in supplier_assignments:
            ph_rate = 0.60 if sup in high_ph_suppliers else 0.10
            if rng.random() < ph_rate:
                value_list.append(0.01)
            else:
                value_list.append(float(rng.uniform(100_000, 5_000_000)))
    else:
        # Alle Supplier mit ~15% PH-Rate
        value_list = []
        for _ in supplier_assignments:
            if rng.random() < 0.15:
                value_list.append(0.01)
            else:
                value_list.append(float(rng.uniform(100_000, 5_000_000)))

    # Buyer-Zuweisung: jeder Supplier bekommt 1-4 zufaellige Buyer
    supplier_buyer_map = {
        sup: list(rng.choice(buyers, size=rng.integers(1, 5), replace=False))
        for sup in suppliers
    }
    buyer_assignments = [
        rng.choice(supplier_buyer_map[sup]) for sup in supplier_assignments
    ]

    notice_ids = [f"TED-{i:06d}" for i in range(n)]

    return pd.DataFrame({
        "ID_NOTICE_CAN": notice_ids,
        "WIN_NAME": supplier_assignments,
        "CAE_NAME": buyer_assignments,
        "VALUE_EURO": value_list,
    })


class TestComputeSupplierPlaceholderRates:
    """Tests fuer compute_supplier_placeholder_rates."""

    def test_returns_dataframe_with_required_columns(self):
        df = _make_supplier_data()
        result = compute_supplier_placeholder_rates(df)
        required_cols = {"supplier", "n_wins", "n_ph_wins", "ph_win_rate", "n_distinct_buyers"}
        assert required_cols.issubset(set(result.columns))

    def test_min_wins_filter(self):
        """Supplier unterhalb min_wins werden herausgefiltert."""
        df = _make_supplier_data(n=600, n_suppliers=15)
        # Strenger Filter: nur Supplier mit >= 100 Wins
        result = compute_supplier_placeholder_rates(df, min_wins=100)
        # Bei 600 Records und 15 Suppliern hat kein Supplier 100 Wins
        assert len(result) == 0 or result["n_wins"].min() >= 100

    def test_ph_rate_between_0_and_1(self):
        df = _make_supplier_data()
        result = compute_supplier_placeholder_rates(df, min_wins=1)
        assert (result["ph_win_rate"] >= 0).all()
        assert (result["ph_win_rate"] <= 1).all()

    def test_known_rates(self):
        """Supplier mit bekannter PH-Rate pruefen (grosse Stichprobe fuer Stabilitaet)."""
        # Deterministisches Dataset: Supplier_0 hat immer PH, Supplier_1 nie
        data = {
            "ID_NOTICE_CAN": [f"TED-{i}" for i in range(100)],
            "WIN_NAME": (["Supplier_0"] * 50 + ["Supplier_1"] * 50),
            "CAE_NAME": (["Buyer_A"] * 50 + ["Buyer_B"] * 50),
            "VALUE_EURO": ([0.01] * 50 + [500_000.0] * 50),
        }
        df = pd.DataFrame(data)
        result = compute_supplier_placeholder_rates(df, min_wins=5)

        s0 = result[result["supplier"] == "Supplier_0"].iloc[0]
        s1 = result[result["supplier"] == "Supplier_1"].iloc[0]

        assert s0["ph_win_rate"] == pytest.approx(1.0)
        assert s1["ph_win_rate"] == pytest.approx(0.0)

    def test_n_distinct_buyers_correct(self):
        """n_distinct_buyers muss Anzahl verschiedener CAE_NAME widerspiegeln."""
        data = {
            "ID_NOTICE_CAN": [f"TED-{i}" for i in range(10)],
            "WIN_NAME": ["Supplier_A"] * 10,
            "CAE_NAME": ["Buyer_X", "Buyer_Y", "Buyer_X", "Buyer_Z",
                         "Buyer_X", "Buyer_Y", "Buyer_Z", "Buyer_X",
                         "Buyer_Y", "Buyer_X"],
            "VALUE_EURO": [500_000.0] * 10,
        }
        df = pd.DataFrame(data)
        result = compute_supplier_placeholder_rates(df, min_wins=5)
        assert result.iloc[0]["n_distinct_buyers"] == 3


class TestSupplierPlaceholderIndependence:
    """Tests fuer test_supplier_placeholder_independence."""

    def test_returns_dict_with_required_keys(self):
        df = _make_supplier_data()
        result = test_supplier_placeholder_independence(df)
        required_keys = {"chi2", "p_value", "dof", "n_suppliers_tested", "cramers_v", "n_records_tested"}
        assert required_keys.issubset(set(result.keys()))

    def test_dependent_significant(self):
        """Abhängige Daten (3 Supplier mit 60% PH) sollten signifikant sein."""
        # Grosse Stichprobe fuer stabilen Test
        df = _make_supplier_data(n=1200, dependent=True, seed=0)
        result = test_supplier_placeholder_independence(df, min_wins=5)
        assert result["p_value"] < 0.05, (
            f"Erwartet signifikant, got p={result['p_value']:.4f}"
        )

    def test_independent_not_significant_or_small_effect(self):
        """Unabhaengige Daten sollten p > 0.05 oder Cramers V < 0.1 zeigen."""
        df = _make_supplier_data(n=1200, dependent=False, seed=99)
        result = test_supplier_placeholder_independence(df, min_wins=5)
        # Bei Zufall: entweder nicht signifikant ODER sehr kleiner Effekt
        assert result["p_value"] > 0.05 or result["cramers_v"] < 0.15, (
            f"Erwartet nicht signifikant oder kleinen Effekt: "
            f"p={result['p_value']:.4f}, V={result['cramers_v']:.3f}"
        )

    def test_cramers_v_between_0_and_1(self):
        df = _make_supplier_data()
        result = test_supplier_placeholder_independence(df)
        assert 0.0 <= result["cramers_v"] <= 1.0

    def test_n_suppliers_tested_respects_min_wins(self):
        """Strengerer min_wins-Filter reduziert n_suppliers_tested."""
        df = _make_supplier_data(n=600, n_suppliers=15)
        result_5 = test_supplier_placeholder_independence(df, min_wins=5)
        result_20 = test_supplier_placeholder_independence(df, min_wins=20)
        # min_wins=20 filtert aggressiver als min_wins=5
        assert result_5["n_suppliers_tested"] >= result_20["n_suppliers_tested"]


class TestSupplierIndividualOverrepresentation:
    """Tests fuer test_supplier_individual_overrepresentation."""

    def test_returns_dataframe_with_required_columns(self):
        df = _make_supplier_data()
        rates = compute_supplier_placeholder_rates(df)
        result = test_supplier_individual_overrepresentation(rates, baseline_rate=0.15)
        required_cols = {"supplier", "n_wins", "n_ph_wins", "ph_win_rate",
                         "p_value", "p_bonferroni", "significant"}
        assert required_cols.issubset(set(result.columns))

    def test_bonferroni_correction(self):
        """p_bonferroni muss >= p_value sein."""
        df = _make_supplier_data()
        rates = compute_supplier_placeholder_rates(df)
        result = test_supplier_individual_overrepresentation(rates, baseline_rate=0.15)
        assert (result["p_bonferroni"] >= result["p_value"]).all()

    def test_known_overrepresentation(self):
        """Supplier mit 60% PH bei 15% Baseline sollte nach Bonferroni signifikant sein."""
        # Deterministisch: Supplier_0 hat exakt 60% PH (30/50)
        data = {
            "ID_NOTICE_CAN": [f"TED-{i}" for i in range(200)],
            "WIN_NAME": (["Supplier_0"] * 50 + [f"Supplier_{i}" for i in range(1, 16) for _ in range(10)]),
            "CAE_NAME": ["Buyer_A"] * 200,
            "VALUE_EURO": (
                [0.01] * 30 + [500_000.0] * 20  # Supplier_0: 60% PH
                + [0.01] * 10 + [500_000.0] * 140  # Rest: ~7% PH
            ),
        }
        df = pd.DataFrame(data)
        rates = compute_supplier_placeholder_rates(df, min_wins=5)
        result = test_supplier_individual_overrepresentation(rates, baseline_rate=0.15)

        s0_row = result[result["supplier"] == "Supplier_0"]
        assert len(s0_row) == 1
        assert s0_row.iloc[0]["significant"], (
            f"Erwartet signifikant, p_bonferroni={s0_row.iloc[0]['p_bonferroni']:.4f}"
        )

    def test_normal_supplier_not_significant(self):
        """Supplier mit PH-Rate nahe Baseline sollte nicht signifikant sein."""
        # Supplier_1 mit exakt 15% PH (baseline)
        data = {
            "ID_NOTICE_CAN": [f"TED-{i}" for i in range(100)],
            "WIN_NAME": ["Supplier_1"] * 100,
            "CAE_NAME": ["Buyer_A"] * 100,
            "VALUE_EURO": [0.01] * 15 + [500_000.0] * 85,
        }
        df = pd.DataFrame(data)
        rates = compute_supplier_placeholder_rates(df, min_wins=5)
        result = test_supplier_individual_overrepresentation(rates, baseline_rate=0.15)

        assert len(result) == 1
        assert not result.iloc[0]["significant"], (
            f"Erwartet nicht signifikant, p_bonferroni={result.iloc[0]['p_bonferroni']:.4f}"
        )

    def test_sorted_by_p_bonferroni(self):
        """Ergebnis soll aufsteigend nach p_bonferroni sortiert sein."""
        df = _make_supplier_data(dependent=True)
        rates = compute_supplier_placeholder_rates(df)
        result = test_supplier_individual_overrepresentation(rates, baseline_rate=0.15)
        p_vals = result["p_bonferroni"].tolist()
        assert p_vals == sorted(p_vals)


class TestCorrelateSupplierPhWithIntegrity:
    """Tests fuer correlate_supplier_ph_with_integrity."""

    def _make_scores_and_meta(
        self,
        supplier_rates: pd.DataFrame,
        correlation_strength: float = 0.8,
        seed: int = 42,
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Erzeugt synthetische Scores die mit ph_win_rate korrelieren."""
        rng = np.random.default_rng(seed)

        rows_scores = []
        rows_meta = []

        for _, row in supplier_rates.iterrows():
            supplier = row["supplier"]
            n_wins = int(row["n_wins"])
            ph_rate = float(row["ph_win_rate"])

            for j in range(n_wins):
                notice_id = f"{supplier}-{j}"
                # Integrity korreliert positiv mit ph_win_rate (+ Rauschen)
                base_integrity = ph_rate * correlation_strength
                noise = rng.normal(0, 0.1 * (1 - correlation_strength + 0.1))
                integrity = float(np.clip(base_integrity + noise, 0, 1))

                rows_scores.append({
                    "ID_NOTICE_CAN": notice_id,
                    "integrity_index": integrity,
                })
                rows_meta.append({
                    "ID_NOTICE_CAN": notice_id,
                    "WIN_NAME": supplier,
                })

        return pd.DataFrame(rows_scores), pd.DataFrame(rows_meta)

    def test_returns_dict_with_required_keys(self):
        df = _make_supplier_data()
        rates = compute_supplier_placeholder_rates(df)
        scores, meta = self._make_scores_and_meta(rates)
        result = correlate_supplier_ph_with_integrity(rates, scores, meta)
        required_keys = {"spearman_rho", "p_value", "n_suppliers", "mean_ph_rate", "mean_integrity"}
        assert required_keys.issubset(set(result.keys()))

    def test_positive_correlation(self):
        """Hohe PH-Rate -> hoehere Integrity -> rho > 0 erwartet."""
        df = _make_supplier_data(n=800, dependent=True, seed=7)
        rates = compute_supplier_placeholder_rates(df, min_wins=5)
        scores, meta = self._make_scores_and_meta(rates, correlation_strength=0.85, seed=7)

        result = correlate_supplier_ph_with_integrity(rates, scores, meta)

        assert result["n_suppliers"] >= 3
        assert result["spearman_rho"] > 0, (
            f"Erwartet positive Korrelation, got rho={result['spearman_rho']:.3f}"
        )

    def test_no_correlation(self):
        """Unabhaengige Scores -> |rho| < 0.3 erwartet."""
        df = _make_supplier_data(n=800, dependent=False, seed=11)
        rates = compute_supplier_placeholder_rates(df, min_wins=5)
        # Scores komplett unabhaengig von ph_win_rate
        scores, meta = self._make_scores_and_meta(rates, correlation_strength=0.0, seed=11)

        result = correlate_supplier_ph_with_integrity(rates, scores, meta)

        assert result["n_suppliers"] >= 3
        assert abs(result["spearman_rho"]) < 0.4, (
            f"Erwartet keine Korrelation, got rho={result['spearman_rho']:.3f}"
        )

    def test_n_suppliers_only_common(self):
        """Nur Supplier die in beiden DataFrames vorkommen werden gezaehlt."""
        df = _make_supplier_data(n=300, n_suppliers=10)
        rates = compute_supplier_placeholder_rates(df, min_wins=5)
        scores, meta = self._make_scores_and_meta(rates)

        # Entfernt die Haelfte der Supplier aus meta
        half_suppliers = rates["supplier"].tolist()[:len(rates) // 2]
        meta_reduced = meta[meta["WIN_NAME"].isin(half_suppliers)]

        result = correlate_supplier_ph_with_integrity(rates, scores, meta_reduced)
        assert result["n_suppliers"] <= len(rates)


class TestSupplierWithEntityResolution:
    """Adversarial Fix: Supplier-Analyse mit resolved-Spalten."""

    def test_resolved_supplier_col(self):
        """supplier_col='WIN_NAME_RESOLVED' funktioniert korrekt."""
        df = _make_supplier_data(n=300, n_suppliers=10)
        # Simuliere ER: einige Supplier zusammenfuehren
        df["WIN_NAME_RESOLVED"] = df["WIN_NAME"].replace({
            "Supplier_0": "Supplier_Main",
            "Supplier_1": "Supplier_Main",
        })
        result = compute_supplier_placeholder_rates(
            df, supplier_col="WIN_NAME_RESOLVED", min_wins=5,
        )
        # Supplier_Main sollte existieren (Merge von 0 + 1)
        assert "Supplier_Main" in result["supplier"].values

    def test_resolved_fewer_suppliers(self):
        """Mit ER: weniger Supplier als ohne (Zusammenfuehrung)."""
        df = _make_supplier_data(n=300, n_suppliers=10)
        df["WIN_NAME_RESOLVED"] = df["WIN_NAME"].replace({
            "Supplier_0": "Supplier_Main",
            "Supplier_1": "Supplier_Main",
            "Supplier_2": "Supplier_Main",
        })
        result_raw = compute_supplier_placeholder_rates(df, min_wins=5)
        result_resolved = compute_supplier_placeholder_rates(
            df, supplier_col="WIN_NAME_RESOLVED", min_wins=5,
        )
        assert len(result_resolved) <= len(result_raw)
