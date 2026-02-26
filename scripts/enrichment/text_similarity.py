"""Text-Similarity via TF-IDF fuer Splitting-Cluster-Analyse.

Vergleicht Ausschreibungstexte innerhalb eines Clusters.
Hohe Cosine-Similarity -> gleicher Leistungsgegenstand -> Splitting-Indiz.
"""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def compute_tfidf_similarity(texts: list[str]) -> np.ndarray:
    """Berechnet paarweise Cosine-Similarity via TF-IDF.

    Args:
        texts: Liste von Texten

    Returns:
        n x n Similarity-Matrix (numpy array)
    """
    if len(texts) < 1:
        return np.array([[]])

    vectorizer = TfidfVectorizer(
        max_features=5000,
        stop_words=None,  # Deutsch — kein eingebauter Stopword-Filter
        min_df=1,
        ngram_range=(1, 2),
    )

    try:
        tfidf_matrix = vectorizer.fit_transform(texts)
    except ValueError:
        # Alle Texte leer
        return np.zeros((len(texts), len(texts)))

    return cosine_similarity(tfidf_matrix)


def compute_cluster_similarity(
    notice_texts: dict[str, str],
) -> dict:
    """Berechnet Intra-Cluster-Similarity fuer einen Splitting-Cluster.

    Args:
        notice_texts: dict notice_id -> Volltext

    Returns:
        dict mit: mean_similarity, max_similarity, min_similarity,
        pairwise (list of dicts: id_a, id_b, similarity)
    """
    ids = list(notice_texts.keys())
    texts = [notice_texts[nid] for nid in ids]

    if len(texts) < 2:
        return {
            "mean_similarity": np.nan,
            "max_similarity": np.nan,
            "min_similarity": np.nan,
            "pairwise": [],
        }

    sim_matrix = compute_tfidf_similarity(texts)

    # Obere Dreiecksmatrix (ohne Diagonale)
    pairwise = []
    similarities = []
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            sim = float(sim_matrix[i, j])
            pairwise.append(
                {
                    "id_a": ids[i],
                    "id_b": ids[j],
                    "similarity": round(sim, 4),
                }
            )
            similarities.append(sim)

    return {
        "mean_similarity": float(np.mean(similarities)),
        "max_similarity": float(np.max(similarities)),
        "min_similarity": float(np.min(similarities)),
        "pairwise": pairwise,
    }
