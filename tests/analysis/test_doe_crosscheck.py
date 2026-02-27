"""Tests für DÖE Cross-Check: Platzhalter-Validierung und Feldabdeckung."""

import csv
import io
import zipfile
from pathlib import Path

import pytest

from scripts.analysis.doe_crosscheck import (
    PLACEHOLDER_THRESHOLD,
    DoeMonthData,
    FieldCoverageStats,
    PlaceholderStats,
    compute_doe_field_coverage,
    compute_doe_placeholder_stats,
    filter_cpv45_notices,
    parse_doe_zip,
)


# --- Hilfsfunktionen für Testdaten ---


def _make_doe_zip(tmp_path: Path, csvs: dict[str, list[dict]]) -> Path:
    """Erstellt eine Test-ZIP-Datei mit DÖE-CSV-Struktur."""
    zip_path = tmp_path / "test.csv.zip"
    with zipfile.ZipFile(zip_path, "w") as zf:
        for name, rows in csvs.items():
            if not rows:
                continue
            buf = io.StringIO()
            writer = csv.DictWriter(buf, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
            zf.writestr(name, buf.getvalue())
    return zip_path


def _make_test_data(
    n_notices: int = 10,
    n_cpv45: int = 6,
    n_with_value: int = 4,
    n_placeholders: int = 1,
    placeholder_value: float = 0.01,
) -> DoeMonthData:
    """Erstellt synthetische DÖE-Testdaten."""
    notices = [
        {"noticeIdentifier": f"notice-{i}", "noticeVersion": "01"}
        for i in range(n_notices)
    ]

    classifications = []
    for i in range(n_notices):
        cpv = "45210000" if i < n_cpv45 else "71000000"
        classifications.append(
            {
                "noticeIdentifier": f"notice-{i}",
                "noticeVersion": "01",
                "lotIdentifier": "",
                "classificationType": "cpv",
                "mainClassificationCode": cpv,
                "additionalClassificationCodes": "",
                "options": "",
            }
        )

    # noticeResult: n_with_value haben Wert, Rest NULL
    notice_results = []
    val_idx = 0
    for i in range(n_cpv45):
        if val_idx < n_with_value:
            if val_idx < n_placeholders:
                value = str(placeholder_value)
            else:
                value = str(50000.0 + i * 10000)
            notice_results.append(
                {
                    "noticeIdentifier": f"notice-{i}",
                    "noticeVersion": "01",
                    "noticeValue": value,
                    "noticeValueCurrency": "EUR",
                    "noticeFrameworkValue": "",
                    "noticeFrameworkValueCurrency": "",
                }
            )
            val_idx += 1
        else:
            notice_results.append(
                {
                    "noticeIdentifier": f"notice-{i}",
                    "noticeVersion": "01",
                    "noticeValue": "",
                    "noticeValueCurrency": "",
                    "noticeFrameworkValue": "",
                    "noticeFrameworkValueCurrency": "",
                }
            )

    purposes = [
        {
            "noticeIdentifier": f"notice-{i}",
            "noticeVersion": "01",
            "lotIdentifier": "",
            "internalIdentifier": "",
            "mainNature": "works",
            "additionalNature": "",
            "title": f"Bauauftrag {i}",
            "estimatedValue": str(100000 + i * 5000) if i % 3 == 0 else "",
            "estimatedValueCurrency": "EUR" if i % 3 == 0 else "",
            "description": "",
        }
        for i in range(n_notices)
    ]

    organisations = [
        {
            "noticeIdentifier": f"notice-{i}",
            "noticeVersion": "01",
            "organisationName": f"Vergabestelle {i}",
            "organisationIdentifier": f"ID-{i}",
            "organisationCity": "Berlin",
            "organisationPostCode": "10115",
            "organisationCountrySubdivision": "DE300",
            "organisationCountryCode": "DEU",
            "organisationInternetAddress": "",
            "organisationNaturalPerson": "",
            "organisationRole": "buyer",
            "buyerProfileURL": "",
            "buyerLegalType": "",
            "buyerContractingEntity": "",
            "winnerSize": "",
            "winnerOwnerNationality": "",
            "winnerListed": "",
        }
        for i in range(n_notices)
    ]

    tenders = [
        {
            "noticeIdentifier": f"notice-{i}",
            "noticeVersion": "01",
            "tenderIdentifier": f"TEN-{i}",
            "lotIdentifier": f"LOT-{i}",
            "tenderValue": str(placeholder_value) if i < n_placeholders else str(60000 + i * 1000),
            "tenderValueCurrency": "EUR",
        }
        for i in range(min(n_with_value, n_cpv45))
    ]

    return DoeMonthData(
        month="2024-06",
        notices=notices,
        notice_results=notice_results,
        classifications=classifications,
        purposes=purposes,
        tenders=tenders,
        organisations=organisations,
    )


# --- Tests ---


class TestFilterCpv45:
    """Tests für CPV-45-Filterung."""

    def test_filters_cpv45_notices(self):
        data = _make_test_data(n_notices=10, n_cpv45=6)
        result = filter_cpv45_notices(data)
        assert len(result) == 6

    def test_empty_classifications(self):
        data = DoeMonthData(month="2024-01")
        result = filter_cpv45_notices(data)
        assert len(result) == 0

    def test_no_cpv45(self):
        data = _make_test_data(n_notices=5, n_cpv45=0)
        result = filter_cpv45_notices(data)
        assert len(result) == 0

    def test_cpv45_subcodes(self):
        """CPV 45210000, 45110000, etc. werden alle erfasst."""
        data = DoeMonthData(
            month="2024-01",
            classifications=[
                {"noticeIdentifier": "a", "mainClassificationCode": "45210000"},
                {"noticeIdentifier": "b", "mainClassificationCode": "45110000"},
                {"noticeIdentifier": "c", "mainClassificationCode": "45000000"},
                {"noticeIdentifier": "d", "mainClassificationCode": "71000000"},
            ],
        )
        result = filter_cpv45_notices(data)
        assert result == {"a", "b", "c"}


class TestPlaceholderStats:
    """Tests für Platzhalter-Statistiken."""

    def test_basic_stats(self):
        data = _make_test_data(
            n_notices=10, n_cpv45=6, n_with_value=4, n_placeholders=1
        )
        stats = compute_doe_placeholder_stats(data)
        assert stats.total_notices == 10
        assert stats.cpv45_notices == 6
        assert stats.results_with_value == 4
        assert stats.results_null == 2
        assert stats.placeholders == 1

    def test_placeholder_rate_valid(self):
        data = _make_test_data(n_cpv45=10, n_with_value=10, n_placeholders=2)
        stats = compute_doe_placeholder_stats(data)
        assert stats.placeholder_rate_valid == pytest.approx(0.2)

    def test_placeholder_rate_total(self):
        data = _make_test_data(n_cpv45=10, n_with_value=5, n_placeholders=1)
        stats = compute_doe_placeholder_stats(data)
        # 1 PH / (5 valide + 5 NULL) = 0.1
        assert stats.placeholder_rate_total == pytest.approx(0.1)

    def test_null_rate(self):
        data = _make_test_data(n_cpv45=10, n_with_value=3, n_placeholders=0)
        stats = compute_doe_placeholder_stats(data)
        # 7 NULL / 10 gesamt = 0.7
        assert stats.null_rate == pytest.approx(0.7)

    def test_no_placeholders(self):
        data = _make_test_data(n_cpv45=5, n_with_value=5, n_placeholders=0)
        stats = compute_doe_placeholder_stats(data)
        assert stats.placeholders == 0
        assert stats.placeholder_rate_valid == 0.0

    def test_all_null(self):
        data = _make_test_data(n_cpv45=5, n_with_value=0, n_placeholders=0)
        stats = compute_doe_placeholder_stats(data)
        assert stats.results_null == 5
        assert stats.placeholder_rate_valid == 0.0
        assert stats.null_rate == 1.0

    def test_zero_division_safe(self):
        """Keine Division durch Null bei leeren Daten."""
        stats = PlaceholderStats(month="2024-01")
        assert stats.placeholder_rate_valid == 0.0
        assert stats.placeholder_rate_total == 0.0
        assert stats.null_rate == 0.0

    def test_threshold_boundary(self):
        """Wert genau auf Schwelle (100 EUR) ist KEIN Platzhalter."""
        data = _make_test_data(n_cpv45=3, n_with_value=3, n_placeholders=0)
        # Manuell einen Wert auf genau 100 setzen
        data.notice_results[0]["noticeValue"] = "100.0"
        stats = compute_doe_placeholder_stats(data)
        assert stats.placeholders == 0

    def test_value_just_below_threshold(self):
        """Wert knapp unter Schwelle (99.99) IST Platzhalter."""
        data = _make_test_data(
            n_cpv45=3, n_with_value=3, n_placeholders=1, placeholder_value=99.99
        )
        stats = compute_doe_placeholder_stats(data)
        assert stats.placeholders == 1

    def test_ignores_non_cpv45(self):
        """noticeResult-Einträge ohne CPV 45 werden ignoriert."""
        data = _make_test_data(n_notices=10, n_cpv45=3, n_with_value=3, n_placeholders=1)
        # Zusätzliches Result für non-CPV45 Notice
        data.notice_results.append(
            {
                "noticeIdentifier": "notice-9",
                "noticeVersion": "01",
                "noticeValue": "0.01",
                "noticeValueCurrency": "EUR",
                "noticeFrameworkValue": "",
                "noticeFrameworkValueCurrency": "",
            }
        )
        stats = compute_doe_placeholder_stats(data)
        assert stats.placeholders == 1  # Nur der CPV-45-Platzhalter


class TestFieldCoverage:
    """Tests für Feldabdeckungs-Analyse."""

    def test_basic_coverage(self):
        data = _make_test_data(n_notices=10, n_cpv45=6, n_with_value=4)
        stats = compute_doe_field_coverage(data)
        assert stats.n_cpv45 == 6
        assert "noticeValue" in stats.coverage
        assert "estimatedValue" in stats.coverage
        assert "buyerName" in stats.coverage
        assert "tenderValue" in stats.coverage

    def test_notice_value_coverage(self):
        data = _make_test_data(n_cpv45=10, n_with_value=8, n_placeholders=0)
        stats = compute_doe_field_coverage(data)
        # 8 von 10 haben Wert
        assert stats.coverage["noticeValue"] == pytest.approx(0.8)

    def test_buyer_coverage_complete(self):
        """Jede Notice hat einen Buyer → 100% Coverage."""
        data = _make_test_data(n_notices=6, n_cpv45=6)
        stats = compute_doe_field_coverage(data)
        assert stats.coverage["buyerName"] == pytest.approx(1.0)

    def test_empty_data(self):
        data = DoeMonthData(month="2024-01")
        stats = compute_doe_field_coverage(data)
        assert stats.n_cpv45 == 0


class TestParseDoeZip:
    """Tests für ZIP-Parsing."""

    def test_parses_all_csvs(self, tmp_path):
        csvs = {
            "notice.csv": [{"noticeIdentifier": "a", "noticeVersion": "01"}],
            "noticeResult.csv": [
                {
                    "noticeIdentifier": "a",
                    "noticeVersion": "01",
                    "noticeValue": "1000",
                    "noticeValueCurrency": "EUR",
                    "noticeFrameworkValue": "",
                    "noticeFrameworkValueCurrency": "",
                }
            ],
            "classification.csv": [
                {
                    "noticeIdentifier": "a",
                    "noticeVersion": "01",
                    "mainClassificationCode": "45210000",
                }
            ],
        }
        zip_path = _make_doe_zip(tmp_path, csvs)
        data = parse_doe_zip(zip_path, "2024-06")
        assert len(data.notices) == 1
        assert len(data.notice_results) == 1
        assert len(data.classifications) == 1

    def test_missing_csv_returns_empty(self, tmp_path):
        """Fehlende CSVs im ZIP → leere Listen."""
        csvs = {"notice.csv": [{"noticeIdentifier": "a", "noticeVersion": "01"}]}
        zip_path = _make_doe_zip(tmp_path, csvs)
        data = parse_doe_zip(zip_path, "2024-06")
        assert len(data.notices) == 1
        assert len(data.notice_results) == 0
        assert len(data.classifications) == 0
