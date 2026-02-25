"""Tests fuer Indikator-Machbarkeitspruefung."""

import numpy as np
import pandas as pd

from scripts.utils.indicator_feasibility import (
    check_indicator_feasibility,
)


class TestCheckIndicatorFeasibility:
    """Machbarkeitspruefung fuer Kern-Indikatoren."""

    def _make_df(self, n: int = 100) -> pd.DataFrame:
        """Erzeugt einen synthetischen TED-DataFrame."""
        rng = np.random.default_rng(42)
        return pd.DataFrame(
            {
                "ID_NOTICE_CAN": [f"notice-{i}" for i in range(n)],
                "NUMBER_OFFERS": rng.choice([1, 2, 3, 5, None], size=n),
                "TOP_TYPE": rng.choice(["OPE", "RES", "NEG", "DAC"], size=n),
                "VALUE_EURO": rng.uniform(100000, 10000000, size=n),
                "AWARD_EST_VALUE_EURO": [None] * (n - 10) + list(rng.uniform(1e6, 5e6, 10)),
                "CAE_NAME": rng.choice(["Stadt A", "Stadt B", "Kreis C"], size=n),
                "WIN_NAME": rng.choice(["Firma X", "Firma Y", None], size=n),
                "CPV": rng.choice(["45210000", "45233120"], size=n),
                "YEAR": rng.choice([2020, 2021, 2022], size=n),
                "DT_DISPATCH": pd.date_range("2020-01-01", periods=n, freq="D"),
                "ID_TYPE": rng.choice([3, 3, 3, 6], size=n),
            }
        )

    def test_returns_all_8_indicators(self):
        df = self._make_df()
        results = check_indicator_feasibility(df)
        assert len(results) == 8

    def test_single_bidder_feasible(self):
        df = self._make_df()
        results = check_indicator_feasibility(df)
        sb = next(r for r in results if r.indicator_id == 1)
        assert sb.feasible is True  # NUMBER_OFFERS hat >50% Coverage

    def test_result_has_required_fields(self):
        df = self._make_df()
        results = check_indicator_feasibility(df)
        for r in results:
            assert hasattr(r, "indicator_id")
            assert hasattr(r, "indicator_name")
            assert hasattr(r, "required_fields")
            assert hasattr(r, "coverage")
            assert hasattr(r, "feasible")
            assert hasattr(r, "notes")

    def test_price_anomaly_limited(self):
        """Preisanomalien eingeschraenkt wg. geringer estimated_value Coverage."""
        df = self._make_df()
        results = check_indicator_feasibility(df)
        pa = next(r for r in results if r.indicator_id == 5)
        # estimated_value Coverage ist <50%, also eingeschraenkt
        assert pa.feasible is False or "eingeschraenkt" in pa.notes.lower()
