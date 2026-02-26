"""Tests fuer Deepdive-Analysen (Phase 4a)."""
import numpy as np
import pandas as pd
import pytest

from scripts.analysis.deepdive import (
    apply_entity_mapping,
    build_network_graph,
    analyze_network_structure,
    decompose_regional_scores,
    compute_controlled_comparison,
    validate_ope_top_n,
    detect_buyer_score_shifts,
    compute_buyer_hhi,
)


class TestApplyEntityMapping:
    """Entity-Resolution-Mappings auf meta-DataFrame anwenden."""

    def test_applies_buyer_mapping(self, tmp_path):
        """Buyer-Namen werden durch canonical_name ersetzt."""
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "CAE_NAME": ["Stadt Geestland(LK Cuxhaven)", "Andere Stadt"],
            "WIN_NAME": ["Firma A", "Firma B"],
        })
        buyer_map = pd.DataFrame({
            "raw_name": ["Stadt Geestland(LK Cuxhaven)", "Andere Stadt"],
            "canonical_name": ["Stadt Geestland", "Andere Stadt"],
            "canonical_id": ["abc", "def"],
        })
        buyer_path = tmp_path / "buyers.parquet"
        buyer_map.to_parquet(buyer_path)

        result = apply_entity_mapping(meta, buyer_mapping_path=str(buyer_path))
        assert "CAE_NAME_RESOLVED" in result.columns
        assert result.iloc[0]["CAE_NAME_RESOLVED"] == "Stadt Geestland"
        # Original bleibt erhalten
        assert result.iloc[0]["CAE_NAME"] == "Stadt Geestland(LK Cuxhaven)"

    def test_falls_back_to_original_name(self, tmp_path):
        """Wenn kein Mapping fuer einen Namen existiert, wird der Originalname verwendet."""
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1],
            "CAE_NAME": ["Unbekannte Stadt"],
            "WIN_NAME": ["Firma X"],
        })
        buyer_map = pd.DataFrame({
            "raw_name": ["Andere Stadt"],
            "canonical_name": ["Andere Stadt"],
            "canonical_id": ["abc"],
        })
        buyer_path = tmp_path / "buyers.parquet"
        buyer_map.to_parquet(buyer_path)

        result = apply_entity_mapping(meta, buyer_mapping_path=str(buyer_path))
        assert result.iloc[0]["CAE_NAME_RESOLVED"] == "Unbekannte Stadt"

    def test_handles_no_mapping_path(self):
        """Ohne Mapping-Pfad wird der Originalname als Resolved uebernommen."""
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1],
            "CAE_NAME": ["Stadt A"],
            "WIN_NAME": ["Firma X"],
        })
        result = apply_entity_mapping(meta)
        assert result.iloc[0]["CAE_NAME_RESOLVED"] == "Stadt A"
        assert result.iloc[0]["WIN_NAME_RESOLVED"] == "Firma X"


class TestBuildNetworkGraph:
    """Bipartiten Netzwerk-Graph aus Buyer-Supplier-Paaren bauen."""

    def _make_pairs(self):
        return pd.DataFrame({
            "CAE_NAME": ["Buyer A", "Buyer A", "Buyer B", "Buyer C"],
            "WIN_NAME": ["Sup X", "Sup Y", "Sup X", "Sup Z"],
            "count": [10, 5, 3, 8],
            "mean_score": [0.4, 0.5, 0.3, 0.6],
            "total_value": [1e7, 5e6, 3e6, 8e6],
        })

    def test_creates_bipartite_graph(self):
        """Nodes haben type-Attribut buyer oder supplier."""
        pairs = self._make_pairs()
        G = build_network_graph(pairs, top_n=100)
        types = {G.nodes[n]["type"] for n in G.nodes}
        assert types == {"buyer", "supplier"}
        # 3 Buyer + 3 Supplier = 6 Nodes (Sup X kommt in 2 Paaren vor, zaehlt nur 1x)
        buyers = [n for n in G.nodes if G.nodes[n]["type"] == "buyer"]
        suppliers = [n for n in G.nodes if G.nodes[n]["type"] == "supplier"]
        assert len(buyers) == 3
        assert len(suppliers) == 3

    def test_respects_top_n(self):
        """Nur die top_n Paare (nach count) werden aufgenommen."""
        pairs = self._make_pairs()
        G = build_network_graph(pairs, top_n=2)
        # Top 2 nach count: (A, X, 10) und (C, Z, 8) → 4 Nodes, 2 Edges
        assert G.number_of_edges() == 2

    def test_edge_attributes(self):
        """Kanten tragen count, mean_score, total_value als Attribute."""
        pairs = self._make_pairs()
        G = build_network_graph(pairs, top_n=100)
        edge_data = G.edges["Buyer A", "Sup X"]
        assert edge_data["count"] == 10
        assert edge_data["mean_score"] == pytest.approx(0.4)
        assert edge_data["total_value"] == pytest.approx(1e7)

    def test_empty_pairs_returns_empty_graph(self):
        """Leere Eingabe ergibt leeren Graph."""
        pairs = pd.DataFrame(columns=["CAE_NAME", "WIN_NAME", "count", "mean_score", "total_value"])
        G = build_network_graph(pairs, top_n=100)
        assert G.number_of_nodes() == 0
        assert G.number_of_edges() == 0


class TestAnalyzeNetworkStructure:
    """Netzwerk-Metriken berechnen."""

    def _make_graph(self):
        """Zwei separate Komponenten: (B1-S1, B1-S2) und (B2-S3)."""
        import networkx as nx
        G = nx.Graph()
        G.add_node("B1", type="buyer")
        G.add_node("B2", type="buyer")
        G.add_node("S1", type="supplier")
        G.add_node("S2", type="supplier")
        G.add_node("S3", type="supplier")
        G.add_edge("B1", "S1", count=5, mean_score=0.4, total_value=5e6)
        G.add_edge("B1", "S2", count=3, mean_score=0.3, total_value=3e6)
        G.add_edge("B2", "S3", count=2, mean_score=0.5, total_value=2e6)
        return G

    def test_finds_connected_components(self):
        G = self._make_graph()
        analysis = analyze_network_structure(G)
        # 2 Komponenten: {B1, S1, S2} und {B2, S3}
        assert len(analysis["components"]) == 2
        sizes = sorted([len(c) for c in analysis["components"]], reverse=True)
        assert sizes == [3, 2]

    def test_identifies_hub_buyers(self):
        """B1 hat Degree 2, B2 hat Degree 1 — B1 ist Hub-Buyer."""
        G = self._make_graph()
        analysis = analyze_network_structure(G)
        hub_buyers = analysis["hub_buyers"]
        assert hub_buyers.iloc[0]["node"] == "B1"
        assert hub_buyers.iloc[0]["degree"] == 2

    def test_identifies_hub_suppliers(self):
        """Alle Supplier haben Degree 1 — kein dominanter Hub."""
        G = self._make_graph()
        analysis = analyze_network_structure(G)
        hub_suppliers = analysis["hub_suppliers"]
        assert all(hub_suppliers["degree"] == 1)

    def test_computes_communities(self):
        """Louvain findet mindestens 1 Community."""
        G = self._make_graph()
        analysis = analyze_network_structure(G)
        assert len(analysis["communities"]) >= 1

    def test_metrics_include_density(self):
        G = self._make_graph()
        analysis = analyze_network_structure(G)
        metrics = analysis["metrics"]
        assert "n_nodes" in metrics
        assert "n_edges" in metrics
        assert "density" in metrics
        assert metrics["n_nodes"] == 5
        assert metrics["n_edges"] == 3


class TestDecomposeRegionalScores:
    """Regionale Score-Unterschiede in Indikator-Beitraege zerlegen."""

    def _make_data(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 7)),
            "integrity_index": [0.3, 0.4, 0.2, 0.5, 0.3, 0.1],
            "ind_1_single_bidder": [0.5, 0.8, 0.3, 0.9, 0.4, 0.1],
            "ind_3_procedure_transparency": [0.1, 0.1, 0.1, 0.7, 0.2, 0.0],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 7)),
            "TAL_LOCATION_NUTS": ["DE5xx", "DE5xx", "DE5xx", "DE4xx", "DE4xx", "DE4xx"],
            "CAE_TOWN": ["Bremen", "Bremen", "Bremen", "Potsdam", "Potsdam", "Potsdam"],
            "TOP_TYPE": ["OPE", "OPE", "NOC", "NOC", "OPE", "OPE"],
            "CPV": ["45210000", "45310000", "45210000", "45210000", "45310000", "45410000"],
            "CAE_NAME": ["Buyer1", "Buyer1", "Buyer2", "Buyer3", "Buyer3", "Buyer4"],
        })
        return scores, meta

    def test_includes_per_indicator_means(self):
        scores, meta = self._make_data()
        result = decompose_regional_scores(scores, meta, level="nuts2", min_count=3)
        assert "mean_single_bidder" in result.columns
        assert "mean_procedure_transparency" in result.columns

    def test_includes_procedure_mix(self):
        scores, meta = self._make_data()
        result = decompose_regional_scores(scores, meta, level="nuts2", min_count=3)
        assert "procedure_mix" in result.columns
        # DE5 (Bremen) hat 2x OPE + 1x NOC
        de5 = result[result["region"] == "DE5"]
        assert len(de5) == 1
        mix = de5.iloc[0]["procedure_mix"]
        assert "OPE" in mix

    def test_respects_min_count(self):
        scores, meta = self._make_data()
        result = decompose_regional_scores(scores, meta, level="nuts2", min_count=100)
        assert len(result) == 0

    def test_sorted_by_mean_score(self):
        scores, meta = self._make_data()
        result = decompose_regional_scores(scores, meta, level="nuts2", min_count=3)
        if len(result) >= 2:
            assert result.iloc[0]["mean_score"] >= result.iloc[1]["mean_score"]


class TestComputeControlledComparison:
    """Regionen bei gleicher Verfahrensart vergleichen."""

    def _make_data(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 7)),
            "integrity_index": [0.3, 0.4, 0.2, 0.5, 0.3, 0.1],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 7)),
            "TAL_LOCATION_NUTS": ["DE5xx", "DE5xx", "DE5xx", "DE4xx", "DE4xx", "DE4xx"],
            "CAE_TOWN": ["Bremen", "Bremen", "Bremen", "Potsdam", "Potsdam", "Potsdam"],
            "TOP_TYPE": ["OPE", "OPE", "OPE", "OPE", "OPE", "OPE"],
        })
        return scores, meta

    def test_controls_for_procedure_type(self):
        scores, meta = self._make_data()
        result = compute_controlled_comparison(scores, meta, control_var="TOP_TYPE", min_count=3)
        assert "control_value" in result.columns
        assert "region" in result.columns
        assert len(result) == 2  # DE5 + DE4, beide nur OPE

    def test_ope_only_comparison(self):
        """Wenn alle OPE sind, wird direkt verglichen."""
        scores, meta = self._make_data()
        result = compute_controlled_comparison(scores, meta, min_count=3)
        de5 = result[result["region"] == "DE5"]
        assert de5.iloc[0]["mean_score"] == pytest.approx(0.3, abs=0.01)

    def test_min_count_filter(self):
        scores, meta = self._make_data()
        result = compute_controlled_comparison(scores, meta, min_count=100)
        assert len(result) == 0


class TestValidateOpeTopN:
    """OPE-Anomalien klassifizieren: plausibel vs. Datenartefakt."""

    def _make_anomalies(self):
        return pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4, 5],
            "integrity_index": [0.8, 0.7, 0.6, 0.55, 0.5],
            "VALUE_EURO": [500, 1e7, 5e6, 3e6, 2e6],  # 500 = Artefakt
            "TOP_TYPE": ["OPE"] * 5,
            "driver": ["price_anomaly"] * 5,
        })

    def _make_meta(self):
        return pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4, 5],
            "VALUE_EURO": [500, 1e7, 5e6, 3e6, 2e6],
            "AWARD_EST_VALUE_EURO": [np.nan, 9e6, np.nan, 2.5e6, np.nan],
            "NUMBER_OFFERS": [np.nan, 1, 3, 1, 2],
            "DT_AWARD": [np.nan, "01/06/20", "15/03/21", "01/09/22", "01/12/23"],
            "CPV": ["45210000", "45210000", "45210000", "45310000", "45310000"],
            "WIN_NAME": [np.nan, "Firma A", "Firma B", "Firma C", "Firma D"],
        })

    def test_classifies_low_value_as_artifact(self):
        """VALUE_EURO < 1000 → mindestens ein Artifact-Reason."""
        anomalies = self._make_anomalies()
        meta = self._make_meta()
        result = validate_ope_top_n(anomalies, meta, top_n=5)
        row1 = result[result["ID_NOTICE_CAN"] == 1].iloc[0]
        # 500 EUR + fehlende Felder → likely_artifact
        assert row1["classification"] == "likely_artifact"

    def test_classifies_missing_fields(self):
        """Fehlende WIN_NAME + DT_AWARD + NUMBER_OFFERS = Artefakt-Hinweis."""
        anomalies = self._make_anomalies()
        meta = self._make_meta()
        result = validate_ope_top_n(anomalies, meta, top_n=5)
        row1 = result[result["ID_NOTICE_CAN"] == 1].iloc[0]
        assert len(row1["artifact_reasons"]) >= 2

    def test_classifies_plausible_anomaly(self):
        """Normaler Preis, alle Felder vorhanden → plausible_anomaly."""
        anomalies = self._make_anomalies()
        meta = self._make_meta()
        result = validate_ope_top_n(anomalies, meta, top_n=5)
        row2 = result[result["ID_NOTICE_CAN"] == 2].iloc[0]
        # 10 Mio EUR, est_value vorhanden, Felder vollstaendig
        assert row2["classification"] in ("plausible_anomaly", "inconclusive")

    def test_respects_top_n(self):
        anomalies = self._make_anomalies()
        meta = self._make_meta()
        result = validate_ope_top_n(anomalies, meta, top_n=3)
        assert len(result) == 3

    def test_includes_value_vs_cpv_median(self):
        anomalies = self._make_anomalies()
        meta = self._make_meta()
        result = validate_ope_top_n(anomalies, meta, top_n=5)
        assert "value_vs_cpv_median" in result.columns


class TestDetectBuyerScoreShifts:
    """Buyer mit abrupten Score-Spruengen zwischen Halbjahren."""

    def _make_data(self):
        # Buyer A: Score-Sprung von 0.2 auf 0.6 in H2-2020
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 11)),
            "integrity_index": [0.2] * 5 + [0.6] * 5,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 11)),
            "CAE_NAME": ["Buyer A"] * 10,
            "DT_DISPATCH": [
                "01/01/20", "15/02/20", "01/03/20", "15/04/20", "01/05/20",
                "01/07/20", "15/08/20", "01/09/20", "15/10/20", "01/11/20",
            ],
        })
        return scores, meta

    def test_finds_score_increase(self):
        scores, meta = self._make_data()
        result = detect_buyer_score_shifts(scores, meta, min_tenders=5)
        assert len(result) == 1
        assert result.iloc[0]["CAE_NAME"] == "Buyer A"
        assert result.iloc[0]["delta"] == pytest.approx(0.4, abs=0.01)

    def test_ignores_buyers_below_min_tenders(self):
        scores, meta = self._make_data()
        result = detect_buyer_score_shifts(scores, meta, min_tenders=20)
        assert len(result) == 0

    def test_sorted_by_absolute_delta(self):
        """Buyer mit groesstem absoluten Sprung steht oben."""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 21)),
            "integrity_index": [0.2] * 5 + [0.6] * 5 + [0.5] * 5 + [0.3] * 5,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 21)),
            "CAE_NAME": ["Buyer A"] * 10 + ["Buyer B"] * 10,
            "DT_DISPATCH": [
                "01/01/20", "15/02/20", "01/03/20", "15/04/20", "01/05/20",
                "01/07/20", "15/08/20", "01/09/20", "15/10/20", "01/11/20",
            ] * 2,
        })
        result = detect_buyer_score_shifts(scores, meta, min_tenders=5)
        assert len(result) == 2
        # Buyer A hat delta 0.4, Buyer B hat delta -0.2 → A zuerst
        assert result.iloc[0]["CAE_NAME"] == "Buyer A"

    def test_handles_buyer_with_single_period(self):
        """Buyer mit nur einem Halbjahr hat keinen Sprung."""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 11)),
            "integrity_index": [0.3] * 10,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 11)),
            "CAE_NAME": ["Buyer A"] * 10,
            "DT_DISPATCH": ["01/03/20"] * 10,  # Alle im gleichen Monat
        })
        result = detect_buyer_score_shifts(scores, meta, min_tenders=5)
        assert len(result) == 0


class TestComputeBuyerHhi:
    """HHI-Konzentrationsindex pro Buyer."""

    def test_monopoly_buyer_hhi_equals_one(self):
        """Buyer mit nur einem Supplier hat HHI = 1.0."""
        meta = pd.DataFrame({
            "CAE_NAME": ["Buyer A"] * 5,
            "WIN_NAME": ["Sup X"] * 5,
            "VALUE_EURO": [1e6] * 5,
        })
        result = compute_buyer_hhi(meta, min_awards=5)
        assert len(result) == 1
        assert result.iloc[0]["hhi"] == pytest.approx(1.0)

    def test_diverse_buyer_hhi_below_half(self):
        """Buyer mit 5 gleich grossen Suppliern hat HHI = 0.2."""
        meta = pd.DataFrame({
            "CAE_NAME": ["Buyer A"] * 5,
            "WIN_NAME": ["S1", "S2", "S3", "S4", "S5"],
            "VALUE_EURO": [1e6] * 5,
        })
        result = compute_buyer_hhi(meta, min_awards=5)
        assert len(result) == 1
        assert result.iloc[0]["hhi"] == pytest.approx(0.2)

    def test_min_awards_filter(self):
        """Buyer mit weniger als min_awards werden ausgeschlossen."""
        meta = pd.DataFrame({
            "CAE_NAME": ["Buyer A"] * 3,
            "WIN_NAME": ["S1", "S2", "S3"],
            "VALUE_EURO": [1e6] * 3,
        })
        result = compute_buyer_hhi(meta, min_awards=5)
        assert len(result) == 0

    def test_includes_top_supplier_info(self):
        """Ergebnis enthaelt top_supplier und top_supplier_share."""
        meta = pd.DataFrame({
            "CAE_NAME": ["Buyer A"] * 5,
            "WIN_NAME": ["Big", "Big", "Big", "Small", "Small"],
            "VALUE_EURO": [3e6, 3e6, 3e6, 1e6, 1e6],
        })
        result = compute_buyer_hhi(meta, min_awards=5)
        assert result.iloc[0]["top_supplier"] == "Big"
        # Big hat 9/11 ≈ 0.818 Anteil
        assert result.iloc[0]["top_supplier_share"] > 0.8
