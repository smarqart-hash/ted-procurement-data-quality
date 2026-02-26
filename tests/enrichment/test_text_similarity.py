"""Tests fuer Text-Similarity (TF-IDF)."""
import numpy as np
import pytest

from scripts.enrichment.text_similarity import (
    compute_cluster_similarity,
    compute_tfidf_similarity,
)


class TestComputeTfidfSimilarity:
    """TF-IDF Cosine Similarity zwischen Texten."""

    def test_identical_texts_similarity_1(self):
        texts = ["Bauarbeiten Neubau Schule", "Bauarbeiten Neubau Schule"]
        matrix = compute_tfidf_similarity(texts)
        assert matrix.shape == (2, 2)
        assert abs(matrix[0, 1] - 1.0) < 0.01

    def test_different_texts_low_similarity(self):
        texts = [
            "Bauarbeiten Neubau Schule Grundstein",
            "Lieferung Bueromoebel Stahl Metall",
        ]
        matrix = compute_tfidf_similarity(texts)
        assert matrix[0, 1] < 0.3

    def test_empty_texts_handled(self):
        texts = ["", "Bauarbeiten"]
        matrix = compute_tfidf_similarity(texts)
        assert matrix.shape == (2, 2)

    def test_single_text_returns_1x1(self):
        matrix = compute_tfidf_similarity(["Nur ein Text"])
        assert matrix.shape == (1, 1)


class TestComputeClusterSimilarity:
    """Intra-Cluster-Similarity fuer Splitting-Analyse."""

    def test_returns_mean_similarity(self):
        texts = {
            "n1": "Neubau Schule Bauarbeiten",
            "n2": "Neubau Schule Sanierung",
            "n3": "Voellig anderes Thema Lieferung",
        }
        result = compute_cluster_similarity(texts)
        assert "mean_similarity" in result
        assert 0.0 <= result["mean_similarity"] <= 1.0

    def test_returns_pairwise_details(self):
        texts = {
            "n1": "Bauarbeiten Schule",
            "n2": "Bauarbeiten Schule",
        }
        result = compute_cluster_similarity(texts)
        assert "pairwise" in result
        assert len(result["pairwise"]) == 1  # 1 Paar bei 2 Notices

    def test_single_notice_returns_nan(self):
        texts = {"n1": "Nur eine Notice"}
        result = compute_cluster_similarity(texts)
        assert np.isnan(result["mean_similarity"])
