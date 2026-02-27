"""Tests für DÖE Cross-Check: Platzhalter-Validierung und Feldabdeckung."""

import csv
import io
import zipfile
from pathlib import Path

import pytest

from scripts.analysis.doe_crosscheck import (
    CPV_DIVISION_LABELS,
    PLACEHOLDER_THRESHOLD,
    CpvSectorStats,
    DoeMonthData,
    FieldCoverageStats,
    PlaceholderStats,
    compute_cpv_sector_comparison,
    compute_doe_field_coverage,
    compute_doe_placeholder_stats,
    compute_doe_temporal_trend,
    filter_cpv45_notices,
    parse_doe_zip,
    compute_sector_independence,
    replicate_h4_in_doe,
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


# --- Hilfsfunktion für Multi-CPV-Testdaten ---


def _make_multi_cpv_data(
    month: str,
    cpv_configs: dict[str, dict],
) -> DoeMonthData:
    """Erstellt DÖE-Testdaten mit mehreren CPV-Divisionen.

    cpv_configs: {"45": {"n": 100, "with_value": 80, "placeholders": 10}, ...}
    """
    notices = []
    classifications = []
    notice_results = []
    idx = 0

    for cpv_div, cfg in cpv_configs.items():
        n = cfg["n"]
        n_val = cfg.get("with_value", n)
        n_ph = cfg.get("placeholders", 0)

        for i in range(n):
            nid = f"notice-{month}-{idx}"
            notices.append({"noticeIdentifier": nid, "noticeVersion": "01"})
            classifications.append(
                {
                    "noticeIdentifier": nid,
                    "mainClassificationCode": f"{cpv_div}000000",
                }
            )

            val_idx_in_cpv = i
            if val_idx_in_cpv < n_val:
                if val_idx_in_cpv < n_ph:
                    value = "0.01"
                else:
                    value = str(50000.0 + i * 1000)
                notice_results.append(
                    {
                        "noticeIdentifier": nid,
                        "noticeVersion": "01",
                        "noticeValue": value,
                        "noticeValueCurrency": "EUR",
                        "noticeFrameworkValue": "",
                        "noticeFrameworkValueCurrency": "",
                    }
                )
            else:
                notice_results.append(
                    {
                        "noticeIdentifier": nid,
                        "noticeVersion": "01",
                        "noticeValue": "",
                        "noticeValueCurrency": "",
                        "noticeFrameworkValue": "",
                        "noticeFrameworkValueCurrency": "",
                    }
                )
            idx += 1

    return DoeMonthData(
        month=month,
        notices=notices,
        classifications=classifications,
        notice_results=notice_results,
    )


# --- Tests für CPV-Branchenvergleich ---


class TestCpvSectorComparison:
    """Tests für compute_cpv_sector_comparison()."""

    def test_single_division_basic(self):
        """1 Monat, 1 CPV → korrekte Counts."""
        data = _make_multi_cpv_data(
            "2024-06",
            {"45": {"n": 100, "with_value": 80, "placeholders": 10}},
        )
        results = compute_cpv_sector_comparison([data], min_notices=10)
        assert len(results) == 1
        s = results[0]
        assert s.cpv_division == "45"
        assert s.total_notices == 100
        assert s.with_value == 80
        assert s.null_count == 20
        assert s.placeholders == 10
        assert s.ph_rate_valid == pytest.approx(10 / 80)
        assert s.ph_rate_total == pytest.approx(10 / 100)
        assert s.null_rate == pytest.approx(20 / 100)

    def test_multi_month_aggregation(self):
        """3 Monate gleicher CPV → Summen stimmen."""
        datasets = [
            _make_multi_cpv_data(
                f"2024-0{i}",
                {"45": {"n": 50, "with_value": 40, "placeholders": 5}},
            )
            for i in range(1, 4)
        ]
        results = compute_cpv_sector_comparison(datasets, min_notices=10)
        assert len(results) == 1
        s = results[0]
        assert s.months_analyzed == 3
        assert s.total_notices == 150
        assert s.with_value == 120
        assert s.placeholders == 15
        assert s.null_count == 30

    def test_min_notices_filter(self):
        """Division mit N < min_notices wird rausgefiltert."""
        data = _make_multi_cpv_data(
            "2024-06",
            {
                "45": {"n": 100, "with_value": 80, "placeholders": 10},
                "31": {"n": 5, "with_value": 3, "placeholders": 1},
            },
        )
        results = compute_cpv_sector_comparison([data], min_notices=50)
        assert len(results) == 1
        assert results[0].cpv_division == "45"

    def test_wilson_ci_contains_point(self):
        """CI enthält Punktschätzer."""
        data = _make_multi_cpv_data(
            "2024-06",
            {"45": {"n": 200, "with_value": 150, "placeholders": 20}},
        )
        results = compute_cpv_sector_comparison([data], min_notices=10)
        s = results[0]
        assert s.ph_ci_lower <= s.ph_rate_valid <= s.ph_ci_upper

    def test_wilson_ci_wider_small_n(self):
        """Kleines N → breiteres CI als grosses N."""
        data = _make_multi_cpv_data(
            "2024-06",
            {
                "45": {"n": 500, "with_value": 400, "placeholders": 40},
                "71": {"n": 60, "with_value": 50, "placeholders": 5},
            },
        )
        results = compute_cpv_sector_comparison([data], min_notices=10)
        big = next(s for s in results if s.cpv_division == "45")
        small = next(s for s in results if s.cpv_division == "71")
        big_width = big.ph_ci_upper - big.ph_ci_lower
        small_width = small.ph_ci_upper - small.ph_ci_lower
        assert small_width > big_width

    def test_both_ph_metrics(self):
        """ph_rate_valid UND ph_rate_total werden berechnet."""
        data = _make_multi_cpv_data(
            "2024-06",
            {"45": {"n": 100, "with_value": 50, "placeholders": 10}},
        )
        results = compute_cpv_sector_comparison([data], min_notices=10)
        s = results[0]
        # PH / valide = 10/50 = 0.2
        assert s.ph_rate_valid == pytest.approx(0.2)
        # PH / gesamt = 10/100 = 0.1
        assert s.ph_rate_total == pytest.approx(0.1)

    def test_empty_input(self):
        """Leere Liste → leere Liste."""
        results = compute_cpv_sector_comparison([], min_notices=10)
        assert results == []

    def test_cpv_label_mapping(self):
        """CPV '45' → 'Bauarbeiten' aus Label-Dict."""
        assert "45" in CPV_DIVISION_LABELS
        assert CPV_DIVISION_LABELS["45"] == "Bauarbeiten"
        assert "71" in CPV_DIVISION_LABELS

    def test_bonferroni_ci_wider(self):
        """Bonferroni-korrigiertes CI (2 Gruppen) ist breiter als unkorrigiertes."""
        data = _make_multi_cpv_data(
            "2024-06",
            {
                "45": {"n": 200, "with_value": 150, "placeholders": 20},
                "71": {"n": 200, "with_value": 150, "placeholders": 30},
            },
        )
        # Mit Bonferroni: alpha=0.05 / 2 Divisionen = 0.025
        results_bonf = compute_cpv_sector_comparison(
            [data], min_notices=10, alpha=0.05
        )
        # Ohne Bonferroni: Trick — 1 Division, kein Bonferroni noetig
        data_single = _make_multi_cpv_data(
            "2024-06",
            {"45": {"n": 200, "with_value": 150, "placeholders": 20}},
        )
        results_single = compute_cpv_sector_comparison(
            [data_single], min_notices=10, alpha=0.05
        )
        bonf_width = (
            results_bonf[0].ph_ci_upper - results_bonf[0].ph_ci_lower
        )
        single_width = (
            results_single[0].ph_ci_upper - results_single[0].ph_ci_lower
        )
        # Bonferroni mit 2 Gruppen hat breiteres CI als mit 1 Gruppe
        assert bonf_width > single_width


class TestSectorIndependence:
    """Tests für test_sector_independence()."""

    def test_chi2_heterogeneous(self):
        """Stark unterschiedliche PH-Raten → p < 0.05."""
        stats = [
            CpvSectorStats(
                cpv_division="45", cpv_label="Bau", months_analyzed=1,
                total_notices=200, with_value=200, null_count=0,
                placeholders=10, ph_rate_valid=0.05, ph_rate_total=0.05,
                ph_ci_lower=0.0, ph_ci_upper=0.1, null_rate=0.0,
            ),
            CpvSectorStats(
                cpv_division="72", cpv_label="IT", months_analyzed=1,
                total_notices=200, with_value=200, null_count=0,
                placeholders=100, ph_rate_valid=0.5, ph_rate_total=0.5,
                ph_ci_lower=0.4, ph_ci_upper=0.6, null_rate=0.0,
            ),
        ]
        result = compute_sector_independence(stats)
        assert result["p_value"] < 0.05
        assert result["cramers_v"] > 0.0
        assert "chi2" in result
        assert "df" in result

    def test_chi2_homogeneous(self):
        """Gleiche PH-Raten → p > 0.05."""
        stats = [
            CpvSectorStats(
                cpv_division="45", cpv_label="Bau", months_analyzed=1,
                total_notices=100, with_value=100, null_count=0,
                placeholders=10, ph_rate_valid=0.1, ph_rate_total=0.1,
                ph_ci_lower=0.0, ph_ci_upper=0.2, null_rate=0.0,
            ),
            CpvSectorStats(
                cpv_division="72", cpv_label="IT", months_analyzed=1,
                total_notices=100, with_value=100, null_count=0,
                placeholders=11, ph_rate_valid=0.11, ph_rate_total=0.11,
                ph_ci_lower=0.0, ph_ci_upper=0.2, null_rate=0.0,
            ),
        ]
        result = compute_sector_independence(stats)
        assert result["p_value"] > 0.05

    def test_cramers_v_returned(self):
        """Return enthält Cramér's V."""
        stats = [
            CpvSectorStats(
                cpv_division="45", cpv_label="Bau", months_analyzed=1,
                total_notices=100, with_value=100, null_count=0,
                placeholders=5, ph_rate_valid=0.05, ph_rate_total=0.05,
                ph_ci_lower=0.0, ph_ci_upper=0.1, null_rate=0.0,
            ),
            CpvSectorStats(
                cpv_division="72", cpv_label="IT", months_analyzed=1,
                total_notices=100, with_value=100, null_count=0,
                placeholders=50, ph_rate_valid=0.5, ph_rate_total=0.5,
                ph_ci_lower=0.4, ph_ci_upper=0.6, null_rate=0.0,
            ),
        ]
        result = compute_sector_independence(stats)
        assert "cramers_v" in result
        assert 0.0 <= result["cramers_v"] <= 1.0


# --- Tests fuer Temporal-Trend ---


class TestComputeDoeTemporal:
    """PH-Rate-Trend ueber Monate."""

    def test_returns_trend_stats(self):
        monthly = [
            {"month": "2024-01", "ph_rate": 0.10, "n": 100},
            {"month": "2024-03", "ph_rate": 0.12, "n": 120},
            {"month": "2024-06", "ph_rate": 0.11, "n": 110},
        ]
        result = compute_doe_temporal_trend(monthly)
        for key in ["slope", "spearman_rho", "spearman_p", "months", "ph_rates"]:
            assert key in result, f"Key {key} fehlt"

    def test_increasing_trend(self):
        """Steigende PH-Raten → positiver Slope."""
        monthly = [
            {"month": f"2024-{i:02d}", "ph_rate": 0.05 + i * 0.02, "n": 100}
            for i in range(1, 7)
        ]
        result = compute_doe_temporal_trend(monthly)
        assert result["slope"] > 0
        assert result["spearman_rho"] > 0

    def test_single_month(self):
        """1 Monat → slope=0, kein Crash."""
        monthly = [{"month": "2024-06", "ph_rate": 0.10, "n": 100}]
        result = compute_doe_temporal_trend(monthly)
        assert result["slope"] == 0.0


# --- Tests fuer H4-Replikation in DOeE ---


class TestReplicateH4InDoe:
    """H4 in DOeE-Daten."""

    def _make_doe_with_groups(self, n_notices=20, n_group=5):
        """Erstellt DÖE-Daten mit Bietergemeinschaften (>1 Winner)."""
        notices = [
            {"noticeIdentifier": f"n-{i}", "noticeVersion": "01"}
            for i in range(n_notices)
        ]
        classifications = [
            {
                "noticeIdentifier": f"n-{i}",
                "mainClassificationCode": "45210000",
            }
            for i in range(n_notices)
        ]
        # receivedSubmissions: Gruppen haben weniger Angebote
        submissions = []
        for i in range(n_notices):
            count = "3" if i < n_group else "7"
            submissions.append({
                "noticeIdentifier": f"n-{i}",
                "noticeVersion": "01",
                "procedureLotResultNumber": "1",
                "receivedSubmissionsCount": count,
                "receivedSubmissionsType": "tenders",
            })
        # organisations: Gruppen haben >1 Winner
        orgs = []
        for i in range(n_notices):
            orgs.append({
                "noticeIdentifier": f"n-{i}",
                "noticeVersion": "01",
                "organisationName": f"Buyer-{i}",
                "organisationRole": "buyer",
            })
            # Winner 1
            orgs.append({
                "noticeIdentifier": f"n-{i}",
                "noticeVersion": "01",
                "organisationName": f"Winner-{i}-A",
                "organisationRole": "winner",
            })
            # Gruppen bekommen Winner 2
            if i < n_group:
                orgs.append({
                    "noticeIdentifier": f"n-{i}",
                    "noticeVersion": "01",
                    "organisationName": f"Winner-{i}-B",
                    "organisationRole": "winner",
                })
        return DoeMonthData(
            month="2024-06",
            notices=notices,
            classifications=classifications,
            organisations=orgs,
            notice_results=[],
            purposes=[],
            tenders=[],
            received_submissions=submissions,
        )

    def test_returns_comparison(self):
        data = self._make_doe_with_groups()
        result = replicate_h4_in_doe([data])
        for key in ["n_group", "n_single", "mean_offers_group", "mean_offers_single",
                     "cohens_d", "data_available"]:
            assert key in result, f"Key {key} fehlt"
        assert result["data_available"] is True

    def test_known_effect(self):
        """Gruppen haben 3 Angebote, Einzel 7 → weniger Angebote bei Gruppen."""
        data = self._make_doe_with_groups(n_notices=40, n_group=15)
        result = replicate_h4_in_doe([data])
        assert result["mean_offers_group"] < result["mean_offers_single"]
        # Cohen's d kann 0 sein wenn alle gleichen Wert haben (std=0)
        assert result["cohens_d"] <= 0

    def test_no_winners_graceful(self):
        """Keine Winner → data_available=False."""
        data = DoeMonthData(
            month="2024-06",
            notices=[{"noticeIdentifier": "a", "noticeVersion": "01"}],
            classifications=[{"noticeIdentifier": "a", "mainClassificationCode": "45210000"}],
            organisations=[{"noticeIdentifier": "a", "organisationRole": "buyer", "organisationName": "X"}],
        )
        result = replicate_h4_in_doe([data])
        assert result["data_available"] is False
