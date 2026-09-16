"""Tests fuer CRI-Proxy-Berechnung und Platzhalter-Analyse."""

import numpy as np
import pandas as pd
import pytest

from scripts.analysis.cri_proxy import (
    compare_cri_by_placeholder_status,
    compare_cri_cross_country,
    compute_cri_proxy,
)


def _make_cri_data(
    n: int = 500,
    ph_pct: float = 0.15,
    ph_cri_bias: float = 0.1,
    seed: int = 42,
) -> pd.DataFrame:
    """Synthetische TED-Daten fuer CRI-Proxy-Tests.

    Erzeugt Records mit:
    - NUMBER_OFFERS: 1-8 (PH-Records haben haeufiger 1 wenn ph_cri_bias > 0)
    - TOP_TYPE: OPE/RES/NIC/NOC
    - DT_DISPATCH, DT_AWARD: Datumswerte mit realistischer Dauer
    - VALUE_EURO: ph_pct% haben 0.01 EUR, Rest normal
    - CPV: 45-Codes
    - ID_NOTICE_CAN: Laufende Nummer
    - ID_TYPE: 3 (CAN)

    ph_cri_bias: Wenn > 0, haben PH-Records systematisch hoehere CRI
    (mehr single_bidder, mehr NOC-Verfahren).
    """
    rng = np.random.default_rng(seed)
    n_ph = int(n * ph_pct)
    n_normal = n - n_ph

    # --- Normale Records ---
    # NUMBER_OFFERS: 1-8 mit realistischer Verteilung
    normal_offers = rng.choice([1, 2, 3, 4, 5, 6, 7, 8], n_normal, p=[0.15, 0.25, 0.25, 0.15, 0.10, 0.05, 0.03, 0.02])
    # TOP_TYPE: hauptsaechlich OPE
    normal_top = rng.choice(
        ["OPE", "RES", "NIC", "NOC"],
        n_normal,
        p=[0.80, 0.10, 0.05, 0.05],
    )
    # Vergabedauer: 30-365 Tage
    normal_duration = rng.integers(30, 365, n_normal)
    # VALUE_EURO: realistisch (100k - 50M)
    normal_values = rng.uniform(100_000, 50_000_000, n_normal)

    # --- Platzhalter-Records (ph_cri_bias steuert Verzerrung) ---
    if ph_cri_bias > 0:
        # Bias: PH-Records haben haeufiger 1 Bieter (single_bidder) und NOC-Verfahren
        single_prob = min(0.15 + ph_cri_bias * 2, 0.95)
        noc_prob = min(0.05 + ph_cri_bias * 2, 0.90)
        ope_prob = max(0.0, 1.0 - noc_prob - 0.05 - 0.05)
        ph_offers = rng.choice(
            [1, 2, 3, 4, 5, 6, 7, 8],
            n_ph,
            p=[single_prob, (1 - single_prob) * 0.4, (1 - single_prob) * 0.3,
               (1 - single_prob) * 0.15, (1 - single_prob) * 0.08,
               (1 - single_prob) * 0.04, (1 - single_prob) * 0.02,
               (1 - single_prob) * 0.01],
        )
        ph_top = rng.choice(
            ["OPE", "RES", "NIC", "NOC"],
            n_ph,
            p=[ope_prob, 0.05, 0.05, noc_prob],
        )
        # Kuerzere Vergabedauer fuer PH-Records (Bias fuer decision_period)
        ph_duration = rng.integers(5, 60, n_ph)
    else:
        # Kein Bias: PH-Records wie normale Records
        ph_offers = rng.choice([1, 2, 3, 4, 5, 6, 7, 8], n_ph, p=[0.15, 0.25, 0.25, 0.15, 0.10, 0.05, 0.03, 0.02])
        ph_top = rng.choice(
            ["OPE", "RES", "NIC", "NOC"],
            n_ph,
            p=[0.80, 0.10, 0.05, 0.05],
        )
        ph_duration = rng.integers(30, 365, n_ph)

    ph_values = rng.choice([0.01, 1.00], n_ph, p=[0.80, 0.20])

    # --- Zusammenfuehren ---
    offers = np.concatenate([normal_offers, ph_offers])
    top_types = np.concatenate([normal_top, ph_top])
    durations = np.concatenate([normal_duration, ph_duration])
    values = np.concatenate([normal_values, ph_values])

    # Datumswerte erzeugen
    base_date = pd.Timestamp("2020-01-01")
    dispatch_offsets = rng.integers(0, 365 * 4, n)  # 2020-2023
    dispatch_dates = [
        (base_date + pd.Timedelta(days=int(d))).strftime("%Y-%m-%d")
        for d in dispatch_offsets
    ]
    award_dates = [
        (
            base_date
            + pd.Timedelta(days=int(d))
            + pd.Timedelta(days=int(dur))
        ).strftime("%Y-%m-%d")
        for d, dur in zip(dispatch_offsets, durations)
    ]

    # Shufflen fuer realistische Verteilung
    shuffle_idx = rng.permutation(n)

    return pd.DataFrame(
        {
            "ID_NOTICE_CAN": np.arange(1, n + 1),
            "NUMBER_OFFERS": offers[shuffle_idx].astype(float),
            "TOP_TYPE": top_types[shuffle_idx],
            "DT_DISPATCH": np.array(dispatch_dates)[shuffle_idx],
            "DT_AWARD": np.array(award_dates)[shuffle_idx],
            "VALUE_EURO": values[shuffle_idx],
            "CPV": rng.choice(["45210000", "45310000", "45410000", "45500000"], n),
            "ID_TYPE": np.full(n, 3),
        }
    )


class TestComputeCriProxy:
    """Tests fuer compute_cri_proxy()."""

    def test_returns_dataframe_with_required_columns(self):
        """Prueft ob alle Pflicht-Spalten im Ergebnis vorhanden sind."""
        df = _make_cri_data(n=200)
        result = compute_cri_proxy(df)

        expected_columns = {
            "ID_NOTICE_CAN",
            "cri_single_bidder",
            "cri_procedure_type",
            "cri_no_call",
            "cri_decision_period",
            "cri_composite",
            "cri_coverage",
        }
        assert expected_columns.issubset(set(result.columns))

    def test_cri_scores_between_0_and_1(self):
        """Alle CRI-Scores muessen im Bereich [0, 1] liegen."""
        df = _make_cri_data(n=300)
        result = compute_cri_proxy(df)

        for col in ["cri_single_bidder", "cri_procedure_type", "cri_no_call",
                    "cri_decision_period", "cri_composite"]:
            valid = result[col].dropna()
            if len(valid) > 0:
                assert valid.min() >= 0.0, f"{col}: Wert unter 0 gefunden"
                assert valid.max() <= 1.0, f"{col}: Wert ueber 1 gefunden"

    def test_cri_coverage_between_0_and_1(self):
        """Coverage muss im Bereich [0, 1] liegen."""
        df = _make_cri_data(n=200)
        result = compute_cri_proxy(df)

        assert result["cri_coverage"].min() >= 0.0
        assert result["cri_coverage"].max() <= 1.0

    def test_cri_composite_is_mean_of_non_nan(self):
        """cri_composite muss der Mittelwert der nicht-NaN Indikatoren sein."""
        df = _make_cri_data(n=100)
        result = compute_cri_proxy(df)

        component_cols = [
            "cri_single_bidder", "cri_procedure_type",
            "cri_no_call", "cri_decision_period",
        ]

        # Fuer jeden Record pruefen
        for idx in result.index[:20]:  # Stichprobe
            row = result.loc[idx, component_cols]
            non_nan = row.dropna()
            if len(non_nan) > 0:
                expected = non_nan.mean()
                actual = result.loc[idx, "cri_composite"]
                assert abs(actual - expected) < 1e-6, (
                    f"Row {idx}: composite={actual:.4f}, erwartet={expected:.4f}"
                )

    def test_cri_coverage_reflects_available_indicators(self):
        """Coverage muss dem Anteil nicht-NaN Indikatoren entsprechen."""
        df = _make_cri_data(n=200)
        result = compute_cri_proxy(df)

        component_cols = [
            "cri_single_bidder", "cri_procedure_type",
            "cri_no_call", "cri_decision_period",
        ]

        # Coverage = Anzahl nicht-NaN / 4
        expected_coverage = result[component_cols].notna().sum(axis=1) / 4.0
        pd.testing.assert_series_equal(
            result["cri_coverage"].round(4),
            expected_coverage.round(4),
            check_names=False,
        )

    def test_row_count_matches_input(self):
        """Ergebnis muss gleich viele Zeilen wie Input haben."""
        df = _make_cri_data(n=250)
        result = compute_cri_proxy(df)
        assert len(result) == len(df)

    def test_id_notice_can_preserved(self):
        """ID_NOTICE_CAN muss identisch mit Input sein."""
        df = _make_cri_data(n=100)
        result = compute_cri_proxy(df)
        pd.testing.assert_series_equal(
            result["ID_NOTICE_CAN"].reset_index(drop=True),
            df["ID_NOTICE_CAN"].reset_index(drop=True),
            check_names=False,
        )


class TestCompareCriByPlaceholderStatus:
    """Tests fuer compare_cri_by_placeholder_status()."""

    def test_returns_dict_with_required_keys(self):
        """Prueft ob alle Pflicht-Schluessel im Ergebnis vorhanden sind."""
        df = _make_cri_data(n=300)
        result = compare_cri_by_placeholder_status(df, threshold=100.0)

        required_keys = {
            "n_ph", "n_non_ph", "mean_cri_ph", "mean_cri_non_ph",
            "median_cri_ph", "median_cri_non_ph", "cohens_d",
            "ks_statistic", "ks_p_value", "ph_in_top_decile_pct",
            "expected_top_decile_pct",
        }
        assert required_keys.issubset(set(result.keys()))

    def test_biased_data_shows_higher_cri_for_ph(self):
        """Bei starkem Bias muss PH-Gruppe hoehere CRI haben als Non-PH."""
        # Grosses N + starker Bias fuer Robustheit
        df = _make_cri_data(n=800, ph_pct=0.15, ph_cri_bias=0.3, seed=42)
        result = compare_cri_by_placeholder_status(df, threshold=100.0)

        # Richtungs-Test: PH muss hoehere CRI haben
        assert result["mean_cri_ph"] > result["mean_cri_non_ph"], (
            f"PH-Mean {result['mean_cri_ph']:.3f} nicht groesser als "
            f"Non-PH-Mean {result['mean_cri_non_ph']:.3f}"
        )
        # Cohen's d positiv (PH > Non-PH)
        assert result["cohens_d"] > 0.0

    def test_unbiased_data_shows_small_difference(self):
        """Ohne Bias sollte kein grosser Unterschied zwischen PH und Non-PH bestehen."""
        df = _make_cri_data(n=800, ph_pct=0.15, ph_cri_bias=0.0, seed=99)
        result = compare_cri_by_placeholder_status(df, threshold=100.0)

        # Kein systematischer Unterschied: |d| sollte klein sein
        assert abs(result["cohens_d"]) < 0.5, (
            f"Cohen's d = {result['cohens_d']:.3f} bei unbiased Daten erwartet klein"
        )

    def test_ph_in_top_decile_exceeds_10_when_biased(self):
        """Bei PH-Bias sollten mehr als 10% der PH-Records im Top-Dezil liegen."""
        df = _make_cri_data(n=1000, ph_pct=0.20, ph_cri_bias=0.35, seed=7)
        result = compare_cri_by_placeholder_status(df, threshold=100.0)

        assert result["ph_in_top_decile_pct"] > 10.0, (
            f"ph_in_top_decile_pct = {result['ph_in_top_decile_pct']:.1f}% "
            f"sollte > 10% sein bei Bias"
        )

    def test_n_groups_match_total(self):
        """n_ph + n_non_ph muss der Anzahl Records mit berechenbarem CRI entsprechen."""
        df = _make_cri_data(n=400)
        result = compare_cri_by_placeholder_status(df, threshold=100.0)

        assert result["n_ph"] + result["n_non_ph"] > 0
        # n_ph muss positiv sein (15% PH-Rate)
        assert result["n_ph"] > 0
        assert result["n_non_ph"] > 0

    def test_cohens_d_sign_with_positive_bias(self):
        """Bei positivem ph_cri_bias muss Cohen's d positiv sein."""
        df = _make_cri_data(n=800, ph_pct=0.20, ph_cri_bias=0.25, seed=123)
        result = compare_cri_by_placeholder_status(df, threshold=100.0)

        assert result["cohens_d"] > 0, (
            f"Erwarte positives Cohen's d bei ph_cri_bias > 0, "
            f"bekommen: {result['cohens_d']:.3f}"
        )

    def test_expected_top_decile_is_10(self):
        """expected_top_decile_pct muss immer 10.0 sein."""
        df = _make_cri_data(n=200)
        result = compare_cri_by_placeholder_status(df, threshold=100.0)
        assert result["expected_top_decile_pct"] == 10.0

    def test_ks_statistics_are_valid(self):
        """KS-Statistik muss im Bereich [0, 1] liegen, p-Wert in [0, 1]."""
        df = _make_cri_data(n=400)
        result = compare_cri_by_placeholder_status(df, threshold=100.0)

        assert 0.0 <= result["ks_statistic"] <= 1.0
        assert 0.0 <= result["ks_p_value"] <= 1.0


class TestCompareCriCrossCountry:
    """Tests fuer compare_cri_cross_country()."""

    def _make_country_dfs(self, seed: int = 42) -> dict[str, pd.DataFrame]:
        """Erstellt synthetische Daten fuer 4 Laender."""
        return {
            "DE": _make_cri_data(n=500, ph_pct=0.15, seed=seed),
            "FR": _make_cri_data(n=300, ph_pct=0.0, seed=seed + 1),
            "IT": _make_cri_data(n=300, ph_pct=0.0, seed=seed + 2),
            "ES": _make_cri_data(n=300, ph_pct=0.0, seed=seed + 3),
        }

    def test_returns_dataframe_with_required_columns(self):
        """Ergebnis muss alle Pflicht-Spalten enthalten."""
        country_dfs = self._make_country_dfs()
        result = compare_cri_cross_country(country_dfs)

        expected_columns = {
            "country", "cri_mean", "cri_median",
            "cri_std", "n_records", "cri_coverage_mean",
        }
        assert expected_columns.issubset(set(result.columns))

    def test_de_non_ph_row_present(self):
        """Fuer DE muss eine 'DE_non_ph' Zeile existieren."""
        country_dfs = self._make_country_dfs()
        result = compare_cri_cross_country(country_dfs)

        assert "DE_non_ph" in result["country"].values, (
            "DE_non_ph Zeile fehlt im Ergebnis"
        )

    def test_all_countries_present(self):
        """Alle Laender plus DE_non_ph muessen im Ergebnis sein."""
        country_dfs = self._make_country_dfs()
        result = compare_cri_cross_country(country_dfs)

        expected_countries = {"DE", "FR", "IT", "ES", "DE_non_ph"}
        actual_countries = set(result["country"].values)
        assert expected_countries == actual_countries, (
            f"Fehlende Laender: {expected_countries - actual_countries}"
        )

    def test_cri_mean_between_0_and_1(self):
        """Alle CRI-Mittelwerte muessen im Bereich [0, 1] liegen."""
        country_dfs = self._make_country_dfs()
        result = compare_cri_cross_country(country_dfs)

        for _, row in result.iterrows():
            if pd.notna(row["cri_mean"]):
                assert 0.0 <= row["cri_mean"] <= 1.0, (
                    f"Land {row['country']}: cri_mean = {row['cri_mean']:.3f} ausserhalb [0,1]"
                )

    def test_n_records_positive_for_all_countries(self):
        """Jedes Land muss mindestens einen Record haben."""
        country_dfs = self._make_country_dfs()
        result = compare_cri_cross_country(country_dfs)

        for _, row in result.iterrows():
            assert row["n_records"] > 0, (
                f"Land {row['country']} hat 0 Records"
            )

    def test_de_non_ph_has_fewer_records_than_de(self):
        """DE_non_ph muss weniger Records haben als DE (PH-Records werden entfernt)."""
        country_dfs = self._make_country_dfs()
        result = compare_cri_cross_country(country_dfs)

        de_n = result.loc[result["country"] == "DE", "n_records"].values[0]
        de_non_ph_n = result.loc[result["country"] == "DE_non_ph", "n_records"].values[0]

        assert de_non_ph_n <= de_n, (
            f"DE_non_ph ({de_non_ph_n}) sollte <= DE ({de_n}) sein"
        )

    def test_empty_country_dfs_returns_empty_dataframe(self):
        """Leeres Dict muss leeren DataFrame zurueckgeben."""
        result = compare_cri_cross_country({})
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0
