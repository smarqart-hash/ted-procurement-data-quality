"""Tests fuer Scoring-Config-Loader."""
import pytest
from scripts.scoring.config_loader import (
    load_scoring_config,
    ScoringConfig,
    IndicatorConfig,
    TED_FIELD_MAP,
)


class TestLoadScoringConfig:
    """Config aus YAML laden."""

    def test_loads_yaml(self):
        config = load_scoring_config()
        assert isinstance(config, ScoringConfig)

    def test_has_7_indicators(self):
        config = load_scoring_config()
        assert len(config.indicators) == 7

    def test_weights_sum_to_one(self):
        config = load_scoring_config()
        total = sum(i.weight for i in config.indicators)
        assert total == pytest.approx(1.0, abs=0.01)

    def test_indicator_has_required_fields(self):
        config = load_scoring_config()
        for ind in config.indicators:
            assert ind.id
            assert ind.name
            assert ind.weight > 0

    def test_min_coverage_default(self):
        config = load_scoring_config()
        assert config.min_coverage == 0.5

    def test_v12_has_min_value_eur(self):
        config = load_scoring_config()
        assert config.min_value_eur == 100

    def test_version_is_1_2(self):
        config = load_scoring_config()
        assert config.version == "1.2.0"


class TestTedFieldMap:
    """TED-Spalten-Mapping."""

    def test_all_scoring_fields_mapped(self):
        required = [
            "num_bids", "procedure_type", "buyer_id", "supplier_id",
            "award_value", "cpv_code", "notice_type", "publication_date",
            "award_date", "notice_id", "year",
        ]
        for field in required:
            assert field in TED_FIELD_MAP, f"{field} nicht gemappt"
            assert TED_FIELD_MAP[field]  # Nicht leer
