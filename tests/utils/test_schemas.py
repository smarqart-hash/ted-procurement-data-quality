# tests/utils/test_schemas.py
"""Tests fuer TED-Record Schema-Validierung."""

from datetime import date

import pytest

from scripts.utils.schemas import TedRecord


class TestTedRecordValid:
    """Gueltige Records muessen akzeptiert werden."""

    def test_minimal_valid_record(self):
        """Minimaler gueltiger Record mit Pflichtfeldern."""
        record = TedRecord(
            notice_id="2020-OJS-123-456789",
            publication_date=date(2020, 6, 15),
            cpv_code="45210000",
            country_code="DE",
            notice_type="CAN",
            procedure_type="open",
        )
        assert record.notice_id == "2020-OJS-123-456789"
        assert record.cpv_code.startswith("45")

    def test_full_record_with_values(self):
        """Record mit allen optionalen Wertfeldern."""
        record = TedRecord(
            notice_id="2021-OJS-050-111222",
            publication_date=date(2021, 3, 12),
            cpv_code="45233120",
            country_code="DE",
            notice_type="CAN",
            procedure_type="restricted",
            estimated_value=5400000.0,
            award_value=5200000.0,
            award_date=date(2021, 7, 1),
            num_bids=3,
            buyer_name="Stadt Beispielhausen",
            buyer_id="DE-12345",
            supplier_name="Bau GmbH",
            supplier_id="DE-67890",
            submission_deadline=date(2021, 5, 1),
        )
        assert record.estimated_value == 5400000.0
        assert record.num_bids == 3


class TestTedRecordInvalid:
    """Ungueltige Records muessen abgelehnt werden."""

    def test_missing_notice_id(self):
        """Record ohne notice_id ist ungueltig."""
        with pytest.raises(Exception):
            TedRecord(
                notice_id=None,
                publication_date=date(2020, 6, 15),
                cpv_code="45210000",
                country_code="DE",
                notice_type="CAN",
                procedure_type="open",
            )

    def test_non_cpv45_rejected(self):
        """CPV-Code der nicht mit 45 beginnt ist ungueltig."""
        with pytest.raises(Exception):
            TedRecord(
                notice_id="2020-OJS-123-456789",
                publication_date=date(2020, 6, 15),
                cpv_code="71000000",
                country_code="DE",
                notice_type="CAN",
                procedure_type="open",
            )

    def test_non_de_rejected(self):
        """Nicht-DE Laendercode ist ungueltig."""
        with pytest.raises(Exception):
            TedRecord(
                notice_id="2020-OJS-123-456789",
                publication_date=date(2020, 6, 15),
                cpv_code="45210000",
                country_code="FR",
                notice_type="CAN",
                procedure_type="open",
            )

    def test_negative_value_rejected(self):
        """Negative Auftragswerte sind ungueltig."""
        with pytest.raises(Exception):
            TedRecord(
                notice_id="2020-OJS-123-456789",
                publication_date=date(2020, 6, 15),
                cpv_code="45210000",
                country_code="DE",
                notice_type="CAN",
                procedure_type="open",
                estimated_value=-100000.0,
            )

    def test_zero_value_rejected(self):
        """Null-Auftragswert ist ungueltig."""
        with pytest.raises(Exception):
            TedRecord(
                notice_id="2020-OJS-123-456789",
                publication_date=date(2020, 6, 15),
                cpv_code="45210000",
                country_code="DE",
                notice_type="CAN",
                procedure_type="open",
                estimated_value=0.0,
            )


class TestTedRecordThresholdPeriod:
    """Schwellenwert-Zuordnung nach Periode."""

    def test_period_2018_2019(self):
        record = TedRecord(
            notice_id="2019-OJS-100-000001",
            publication_date=date(2019, 3, 1),
            cpv_code="45000000",
            country_code="DE",
            notice_type="CAN",
            procedure_type="open",
            estimated_value=5500000.0,
        )
        assert record.threshold_period == "2018-2019"
        assert record.threshold_eur == 5548000

    def test_period_2020_2021(self):
        record = TedRecord(
            notice_id="2020-OJS-200-000002",
            publication_date=date(2020, 6, 1),
            cpv_code="45000000",
            country_code="DE",
            notice_type="CAN",
            procedure_type="open",
            estimated_value=5400000.0,
        )
        assert record.threshold_period == "2020-2021"
        assert record.threshold_eur == 5350000

    def test_period_2022_2023(self):
        record = TedRecord(
            notice_id="2023-OJS-050-000003",
            publication_date=date(2023, 2, 1),
            cpv_code="45000000",
            country_code="DE",
            notice_type="CAN",
            procedure_type="open",
            estimated_value=5400000.0,
        )
        assert record.threshold_period == "2022-2023"
        assert record.threshold_eur == 5382000

    def test_normalized_ratio(self):
        """ratio = value / threshold_in_period."""
        record = TedRecord(
            notice_id="2020-OJS-100-000004",
            publication_date=date(2020, 6, 1),
            cpv_code="45000000",
            country_code="DE",
            notice_type="CAN",
            procedure_type="open",
            estimated_value=5350000.0,
        )
        assert record.value_threshold_ratio == pytest.approx(1.0, abs=0.001)
