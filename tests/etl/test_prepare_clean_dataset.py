"""Tests fuer Datensatz-Bereinigung."""

import numpy as np
import pandas as pd

from scripts.etl.prepare_clean_dataset import CleaningResult, clean_dataset


class TestCleanDataset:
    """Tests fuer die Bereinigungspipeline."""

    def _make_raw_df(self, n: int = 50) -> pd.DataFrame:
        rng = np.random.default_rng(42)
        return pd.DataFrame(
            {
                "ID_NOTICE_CAN": [f"2020-OJS-{i:03d}-000{i}" for i in range(n)],
                "YEAR": rng.choice([2018, 2019, 2020, 2021, 2022, 2023], size=n),
                "CPV": [45210000] * n,
                "ISO_COUNTRY_CODE": ["DE"] * n,
                "TOP_TYPE": rng.choice(["OPE", "RES", "NEG"], size=n),
                "VALUE_EURO": rng.uniform(100000, 10000000, size=n),
                "NUMBER_OFFERS": rng.choice([1, 2, 3, None], size=n),
                "CAE_NAME": rng.choice(["Stadt A", "Stadt B"], size=n),
                "WIN_NAME": rng.choice(["Firma X", None], size=n),
                "DT_DISPATCH": ["15/06/20"] * n,
            }
        )

    def test_returns_cleaning_result(self):
        df = self._make_raw_df()
        result = clean_dataset(df)
        assert isinstance(result, CleaningResult)
        assert len(result.df_clean) <= len(df)

    def test_removes_exact_duplicates(self):
        df = self._make_raw_df(10)
        df_with_dups = pd.concat([df, df.iloc[:2]], ignore_index=True)
        result = clean_dataset(df_with_dups)
        assert result.duplicates_removed >= 2

    def test_negative_values_removed(self):
        df = self._make_raw_df(10)
        df.loc[0, "VALUE_EURO"] = -100000
        result = clean_dataset(df)
        values = result.df_clean["VALUE_EURO"]
        assert (values > 0).all() or values.isna().any()

    def test_zero_values_removed(self):
        df = self._make_raw_df(10)
        df.loc[0, "VALUE_EURO"] = 0.0
        result = clean_dataset(df)
        non_null_values = result.df_clean["VALUE_EURO"].dropna()
        assert (non_null_values > 0).all()

    def test_has_data_source_column(self):
        df = self._make_raw_df()
        result = clean_dataset(df)
        assert "data_source" in result.df_clean.columns
        assert (result.df_clean["data_source"] == "ted_csv").all()

    def test_summary_stats_populated(self):
        df = self._make_raw_df()
        result = clean_dataset(df)
        assert result.records_input > 0
        assert result.records_output > 0
        assert result.records_output <= result.records_input
