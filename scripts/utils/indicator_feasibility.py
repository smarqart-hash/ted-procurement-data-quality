"""Machbarkeitspruefung: Welche Indikatoren sind mit den Daten berechenbar?"""
from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class FeasibilityResult:
    """Ergebnis der Machbarkeitspruefung fuer einen Indikator."""

    indicator_id: int
    indicator_name: str
    required_fields: tuple[str, ...]
    coverage: dict[str, float]
    feasible: bool
    notes: str


# Indikator-Definitionen: welche Felder braucht jeder Indikator?
INDICATOR_DEFINITIONS = [
    {
        "id": 1,
        "name": "Single Bidder",
        "fields": ("NUMBER_OFFERS",),
        "min_coverage": 0.50,
    },
    {
        "id": 2,
        "name": "Kurze Fristen",
        "fields": ("DT_DISPATCH", "DT_AWARD"),
        "min_coverage": 0.50,
    },
    {
        "id": 3,
        "name": "Verfahrenswechsel",
        "fields": ("TOP_TYPE",),
        "min_coverage": 0.80,
    },
    {
        "id": 4,
        "name": "Repeat Winner",
        "fields": ("WIN_NAME", "CAE_NAME"),
        "min_coverage": 0.50,
    },
    {
        "id": 5,
        "name": "Preisanomalien",
        "fields": ("AWARD_EST_VALUE_EURO", "VALUE_EURO"),
        "min_coverage": 0.50,
    },
    {
        "id": 6,
        "name": "Auftragssplitting",
        "fields": ("CAE_NAME", "CPV", "VALUE_EURO", "YEAR"),
        "min_coverage": 0.50,
    },
    {
        "id": 7,
        "name": "Keine Bekanntmachung",
        "fields": ("ID_TYPE",),
        "min_coverage": 0.80,
    },
    {
        "id": 8,
        "name": "Vertragsnachtraege",
        "fields": ("ID_TYPE",),
        "min_coverage": 0.50,
    },
]


def check_indicator_feasibility(
    df: pd.DataFrame,
) -> list[FeasibilityResult]:
    """Prueft Machbarkeit aller 8 Kern-Indikatoren gegen den DataFrame.

    Bewertet Coverage der benoetigten Felder und gibt Machbarkeits-Urteil ab.
    """
    results = []
    for defn in INDICATOR_DEFINITIONS:
        coverage = {}
        notes_parts = []
        all_above_min = True

        for field in defn["fields"]:
            if field in df.columns:
                cov = float(df[field].notna().mean())
                coverage[field] = round(cov, 3)
                if cov < defn["min_coverage"]:
                    all_above_min = False
                    notes_parts.append(
                        f"{field}: {cov:.1%} Coverage "
                        f"(unter {defn['min_coverage']:.0%} Minimum)"
                    )
            else:
                coverage[field] = 0.0
                all_above_min = False
                notes_parts.append(f"{field}: Spalte fehlt im Datensatz")

        # Spezial-Logik pro Indikator
        if defn["id"] == 5:  # Preisanomalien
            est_cov = coverage.get("AWARD_EST_VALUE_EURO", 0.0)
            val_cov = coverage.get("VALUE_EURO", 0.0)
            if est_cov < 0.50 and val_cov >= 0.50:
                notes_parts.append(
                    "Eingeschraenkt: estimated_value unbrauchbar, "
                    "nur VALUE_EURO verfuegbar"
                )
                all_above_min = False

        if defn["id"] == 6:  # Auftragssplitting
            notes_parts.append(
                "Eingeschraenkt: TED nur Oberschwellenvergaben, "
                "Splitting unter Schwellenwert unsichtbar"
            )

        if defn["id"] == 7:  # Keine Bekanntmachung
            notes_parts.append(
                "Pruefe ob CN-Records (Contract Notices) im Datensatz "
                "enthalten sind"
            )

        if defn["id"] == 8:  # Vertragsnachtraege
            notes_parts.append(
                "Pruefe ob Modification-Notices im Datensatz enthalten "
                "oder separat zu laden"
            )

        missing_fields = [n for n in notes_parts if "fehlt" in n.lower()]
        feasible = all_above_min and len(missing_fields) == 0
        notes = "; ".join(notes_parts) if notes_parts else "Alle Felder verfuegbar"

        results.append(
            FeasibilityResult(
                indicator_id=defn["id"],
                indicator_name=defn["name"],
                required_fields=defn["fields"],
                coverage=coverage,
                feasible=feasible,
                notes=notes,
            )
        )

    return results
