# scripts/utils/schemas.py
"""Pydantic-Schemas fuer TED-Vergaberecords (CPV 45, DE)."""

from datetime import date
from typing import Optional

from pydantic import BaseModel, computed_field, field_validator

# EU-Schwellenwerte Bauleistungen — aus config/scoring_v1.yaml
THRESHOLD_HISTORY: dict[str, int] = {
    "2018-2019": 5548000,
    "2020-2021": 5350000,
    "2022-2023": 5382000,
}


def get_threshold_period(pub_date: date) -> str:
    """Bestimmt die Schwellenwert-Periode anhand des Publikationsdatums."""
    year = pub_date.year
    if year in (2018, 2019):
        return "2018-2019"
    elif year in (2020, 2021):
        return "2020-2021"
    elif year in (2022, 2023):
        return "2022-2023"
    raise ValueError(f"Publikationsjahr {year} liegt ausserhalb des Analysezeitraums 2018-2023")


class TedRecord(BaseModel):
    """Ein TED-Vergaberecord fuer CPV 45 (Bauarbeiten), Deutschland."""

    # Pflichtfelder
    notice_id: str
    publication_date: date
    cpv_code: str
    country_code: str
    notice_type: str
    procedure_type: str

    # Optionale Wertfelder
    estimated_value: Optional[float] = None
    award_value: Optional[float] = None
    award_date: Optional[date] = None
    num_bids: Optional[int] = None
    submission_deadline: Optional[date] = None

    # Optionale Organisations-Felder
    buyer_name: Optional[str] = None
    buyer_id: Optional[str] = None
    supplier_name: Optional[str] = None
    supplier_id: Optional[str] = None

    # Datenquelle (Lizenz-Tracking)
    data_source: str = "ted_csv"

    @field_validator("cpv_code")
    @classmethod
    def cpv_must_be_45(cls, v: str) -> str:
        """CPV-Code muss mit '45' beginnen (Bauarbeiten)."""
        if not v.startswith("45"):
            raise ValueError(f"CPV-Code muss mit '45' beginnen, ist aber '{v}'")
        return v

    @field_validator("country_code")
    @classmethod
    def country_must_be_de(cls, v: str) -> str:
        """Laendercode muss DE oder DEU sein."""
        if v.upper() not in ("DE", "DEU"):
            raise ValueError(f"Laendercode muss DE/DEU sein, ist aber '{v}'")
        return v.upper()

    @field_validator("estimated_value", "award_value")
    @classmethod
    def value_must_be_positive(cls, v: Optional[float]) -> Optional[float]:
        """Auftragswerte muessen strikt positiv sein."""
        if v is not None and v <= 0:
            raise ValueError(f"Auftragswert muss positiv sein, ist aber {v}")
        return v

    @computed_field
    @property
    def threshold_period(self) -> str:
        """Schwellenwert-Periode basierend auf Publikationsdatum."""
        return get_threshold_period(self.publication_date)

    @computed_field
    @property
    def threshold_eur(self) -> int:
        """EU-Schwellenwert der zugehoerigen Periode in EUR."""
        return THRESHOLD_HISTORY[self.threshold_period]

    @computed_field
    @property
    def value_threshold_ratio(self) -> Optional[float]:
        """Normalisierter Wert: estimated_value / Schwellenwert der Periode."""
        if self.estimated_value is None:
            return None
        return self.estimated_value / self.threshold_eur
