"""Tests fuer Entity Resolution (Name-Normalisierung + Clustering)."""

from scripts.utils.entity_resolution import (
    ClusterResult,
    cluster_names,
    normalize_name,
)


class TestNormalizeName:
    """Normalisierung von Organisationsnamen."""

    def test_lowercase(self):
        assert normalize_name("Stadt BERLIN") == "stadt berlin"

    def test_strip_whitespace(self):
        assert normalize_name("  Stadt Berlin  ") == "stadt berlin"

    def test_strip_legal_form_gmbh(self):
        assert normalize_name("Siemens GmbH") == "siemens"

    def test_strip_legal_form_ag(self):
        assert normalize_name("Siemens AG") == "siemens"

    def test_strip_legal_form_gmbh_co_kg(self):
        assert normalize_name("Weiss GmbH & Co. KG") == "weiss"

    def test_strip_legal_form_se(self):
        assert normalize_name("Lindner SE") == "lindner"

    def test_strip_legal_form_ev(self):
        assert normalize_name("Verein e.V.") == "verein"

    def test_replace_umlauts(self):
        result = normalize_name("Münchner Bäder-Betriebe")
        assert "muenchner" in result
        assert "baeder" in result

    def test_collapse_multiple_spaces(self):
        assert normalize_name("Stadt   Berlin") == "stadt berlin"

    def test_strip_parenthetical(self):
        result = normalize_name("DB Netz AG (Bukr 16)")
        assert "bukr" not in result

    def test_empty_string(self):
        assert normalize_name("") == ""

    def test_none_returns_empty(self):
        assert normalize_name(None) == ""


class TestClusterNames:
    """Fuzzy-Clustering von normalisierten Namen."""

    def test_exact_duplicates_clustered(self):
        names = ["Stadt Berlin", "Stadt Berlin", "Stadt München"]
        result = cluster_names(names, threshold=90)
        assert len(result.clusters) <= 2

    def test_similar_names_clustered(self):
        names = [
            "Berliner Wasserbetriebe",
            "Berliner Wasserbetriebe AöR",
            "Stadt München",
        ]
        result = cluster_names(names, threshold=80)
        assert len(result.clusters) <= 2

    def test_different_names_not_clustered(self):
        names = ["Stadt Berlin", "Siemens AG", "Deutsche Bahn"]
        result = cluster_names(names, threshold=90)
        assert len(result.clusters) == 3

    def test_result_has_mapping(self):
        names = ["Stadt Berlin", "Stadt München"]
        result = cluster_names(names, threshold=90)
        assert isinstance(result.name_to_cluster, dict)
        assert len(result.name_to_cluster) == 2

    def test_cluster_result_fields(self):
        names = ["A", "B"]
        result = cluster_names(names, threshold=90)
        assert isinstance(result, ClusterResult)
        assert hasattr(result, "clusters")
        assert hasattr(result, "name_to_cluster")
        assert hasattr(result, "n_input")
        assert hasattr(result, "n_clusters")
