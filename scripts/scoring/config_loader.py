"""Laedt Scoring-Konfiguration aus YAML."""
from dataclasses import dataclass
from pathlib import Path

import yaml


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
CONFIG_PATH = PROJECT_ROOT / "config" / "scoring_v1.2.yaml"

# Mapping: Config-Feldnamen → TED-CSV-Spaltennamen
TED_FIELD_MAP = {
    "num_bids": "NUMBER_OFFERS",
    "procedure_type": "TOP_TYPE",
    "buyer_id": "CAE_NAME",
    "supplier_id": "WIN_NAME",
    "award_value": "VALUE_EURO",
    "estimated_value": "AWARD_EST_VALUE_EURO",
    "cpv_code": "CPV",
    "notice_type": "ID_TYPE",
    "publication_date": "DT_DISPATCH",
    "award_date": "DT_AWARD",
    "notice_id": "ID_NOTICE_CAN",
    "year": "YEAR",
}


@dataclass(frozen=True)
class IndicatorConfig:
    """Konfiguration eines einzelnen Indikators."""

    id: str
    name: str
    weight: float
    description: str


@dataclass(frozen=True)
class ScoringConfig:
    """Gesamt-Scoring-Konfiguration."""

    version: str
    indicators: tuple[IndicatorConfig, ...]
    min_coverage: float
    aggregation: str
    temporal_baseline: str
    covid_period: str
    min_value_eur: float


def load_scoring_config(path: Path = CONFIG_PATH) -> ScoringConfig:
    """Laedt Scoring-Config aus YAML-Datei."""
    with open(path) as f:
        raw = yaml.safe_load(f)

    indicators = tuple(
        IndicatorConfig(
            id=ind["id"],
            name=ind["name"],
            weight=ind["weight"],
            description=ind["description"],
        )
        for ind in raw["indicators"]
    )

    rules = raw["scoring_rules"]
    return ScoringConfig(
        version=raw["version"],
        indicators=indicators,
        min_coverage=rules["min_coverage"],
        aggregation=rules["aggregation"],
        temporal_baseline=rules["temporal_baseline"],
        covid_period=rules["covid_period"],
        min_value_eur=rules.get("min_value_eur", 0.0),
    )
