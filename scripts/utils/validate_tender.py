# scripts/utils/validate_tender.py
"""Plausibilitaetspruefungen fuer TED-Vergaberecords."""

from dataclasses import dataclass, field

import pandas as pd

# Felder die niemals null sein duerfen
REQUIRED_FIELDS = ["notice_id", "publication_date", "cpv_code", "country_code"]

# Felder fuer Null-Report (wie oft fehlen sie?)
TRACKED_FIELDS = [
    "notice_id",
    "publication_date",
    "cpv_code",
    "country_code",
    "notice_type",
    "procedure_type",
    "estimated_value",
    "award_value",
    "award_date",
    "num_bids",
    "submission_deadline",
    "buyer_name",
    "buyer_id",
    "supplier_name",
    "supplier_id",
]

# Schwellenwert fuer Abbruch-Empfehlung
ABORT_THRESHOLD = 0.05


@dataclass
class ValidationResult:
    """Ergebnis der DataFrame-Validierung."""

    total_count: int = 0
    invalid_count: int = 0
    errors: list[str] = field(default_factory=list)
    null_report: dict[str, float] = field(default_factory=dict)

    @property
    def is_valid(self) -> bool:
        """True wenn keine ungueltigen Records gefunden."""
        return self.invalid_count == 0

    @property
    def invalid_rate(self) -> float:
        """Anteil ungueltiger Records am Gesamt-DataFrame."""
        if self.total_count == 0:
            return 0.0
        return self.invalid_count / self.total_count

    @property
    def abort_recommended(self) -> bool:
        """True wenn Abbruch empfohlen (>5% ungueltig)."""
        return self.invalid_rate > ABORT_THRESHOLD


def validate_tender_df(df: pd.DataFrame) -> ValidationResult:
    """Validiert einen DataFrame mit TED-Records.

    Prueft: Pflichtfelder, Wertebereich, zeitliche Konsistenz.
    Erzeugt Null-Report fuer alle getrackten Felder.

    Args:
        df: DataFrame mit TED-Vergaberecords.

    Returns:
        ValidationResult mit Fehlerdetails und Null-Report.
    """
    result = ValidationResult(total_count=len(df))
    invalid_mask = pd.Series(False, index=df.index)

    # Pflichtfelder pruefen
    for field_name in REQUIRED_FIELDS:
        if field_name in df.columns:
            nulls = df[field_name].isna()
            if nulls.any():
                count = int(nulls.sum())
                result.errors.append(f"{field_name}: {count} fehlende Werte")
                invalid_mask = invalid_mask | nulls

    # Negative/Null-Werte pruefen
    for value_field in ["estimated_value", "award_value"]:
        if value_field in df.columns:
            bad_values = df[value_field].notna() & (df[value_field] <= 0)
            if bad_values.any():
                count = int(bad_values.sum())
                result.errors.append(f"{value_field}: {count} nicht-positive Werte")
                invalid_mask = invalid_mask | bad_values

    # Zeitliche Konsistenz: award_date nach publication_date
    # AUSNAHME: Bei CAN (Contract Award Notice) ist award_date VOR dispatch normal
    # (EU-Richtlinie 2014/24/EU: 30 Tage nach Zuschlag fuer CAN-Veroeffentlichung)
    if "award_date" in df.columns and "publication_date" in df.columns:
        both_present = df["award_date"].notna() & df["publication_date"].notna()
        if both_present.any():
            date_check = df.loc[both_present].copy()
            award_dt = pd.to_datetime(date_check["award_date"], format="mixed", dayfirst=True)
            pub_dt = pd.to_datetime(date_check["publication_date"], format="mixed", dayfirst=True)
            days_diff = (pub_dt - award_dt).dt.days

            # Bei CAN: award_date darf bis 365 Tage vor publication_date liegen
            is_can = (
                date_check.get("notice_type", pd.Series("", index=date_check.index))
                .astype(str)
                .str.upper()
                .isin(["CAN", "CONTRACT AWARD"])
            )
            bad_dates = pd.Series(False, index=date_check.index)

            # Nicht-CAN: award_date vor publication_date ist Fehler
            bad_dates = bad_dates | (~is_can & (award_dt < pub_dt))
            # CAN: award_date > 365 Tage vor publication_date ist verdaechtig
            bad_dates = bad_dates | (is_can & (days_diff > 365))

            if bad_dates.any():
                count = int(bad_dates.sum())
                result.errors.append(
                    f"Zeitliche Inkonsistenz (award/publication): {count} Records"
                )
                invalid_mask.loc[bad_dates[bad_dates].index] = True

    result.invalid_count = int(invalid_mask.sum())

    # Null-Report: Anteil fehlender Werte pro Feld
    for field_name in TRACKED_FIELDS:
        if field_name in df.columns:
            null_rate = float(df[field_name].isna().mean())
            result.null_report[field_name] = round(null_rate, 4)
        else:
            # Feld fehlt komplett = 100% null
            result.null_report[field_name] = 1.0

    return result
