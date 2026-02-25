"""Entity Resolution: Name-Normalisierung und Fuzzy-Clustering.

Dedupliziert Organisationsnamen (Auftraggeber/Auftragnehmer) durch:
1. Normalisierung (Lowercase, Rechtsform-Strip, Umlaut-Ersetzung)
2. Fuzzy-Matching via rapidfuzz (Token Sort Ratio)
3. Greedy-Clustering mit konfigurierbarem Schwellenwert
"""

import re
from dataclasses import dataclass

from rapidfuzz import fuzz


# Rechtsformen die entfernt werden (sortiert nach Laenge, laengste zuerst)
LEGAL_FORMS = [
    r"\bGmbH\s*&\s*Co\.?\s*KG\b",
    r"\bGmbH\s*&\s*Co\.?\s*OHG\b",
    r"\bGmbH\b",
    r"\bmbH\b",
    r"\bAG\b",
    r"\bSE\b",
    r"\be\.?\s*V\.?\b",
    r"\bAöR\b",
    r"\bA[oö]R\b",
    r"\bKG\b",
    r"\bOHG\b",
    r"\bKdöR\b",
    r"\bGbR\b",
]

# Umlaut-Mapping
UMLAUT_MAP = {
    "ä": "ae",
    "ö": "oe",
    "ü": "ue",
    "Ä": "Ae",
    "Ö": "Oe",
    "Ü": "Ue",
    "ß": "ss",
}


@dataclass
class ClusterResult:
    """Ergebnis des Fuzzy-Clusterings."""

    clusters: dict[str, list[str]]  # canonical_name -> [varianten]
    name_to_cluster: dict[str, str]  # original_name -> canonical_name
    n_input: int
    n_clusters: int


def normalize_name(name: str | None) -> str:
    """Normalisiert einen Organisationsnamen.

    Schritte:
    1. None/leer abfangen
    2. Klammer-Zusaetze entfernen
    3. Rechtsformen entfernen
    4. Umlaute ersetzen
    5. Lowercase + Whitespace normalisieren
    """
    if not name:
        return ""

    result = str(name).strip()

    # Klammer-Zusaetze entfernen: "(Bukr 16)", "(Abt. Bau)"
    result = re.sub(r"\([^)]*\)", "", result)

    # Rechtsformen entfernen
    for pattern in LEGAL_FORMS:
        result = re.sub(pattern, "", result, flags=re.IGNORECASE)

    # Umlaute ersetzen
    for umlaut, replacement in UMLAUT_MAP.items():
        result = result.replace(umlaut, replacement)

    # Lowercase
    result = result.lower()

    # Sonderzeichen durch Space ersetzen (behalte Buchstaben, Zahlen, Space)
    result = re.sub(r"[^a-z0-9\s]", " ", result)

    # Mehrfach-Spaces kollabieren + trim
    result = re.sub(r"\s+", " ", result).strip()

    return result


def cluster_names(
    names: list[str],
    threshold: int = 85,
) -> ClusterResult:
    """Clustert eine Liste von Namen per Fuzzy-Matching.

    Args:
        names: Liste von Original-Namen
        threshold: Mindest-Aehnlichkeit fuer Cluster (0-100)

    Returns:
        ClusterResult mit Cluster-Zuordnung
    """
    unique_names = list(set(names))
    normalized = {name: normalize_name(name) for name in unique_names}

    # Greedy-Clustering: erster passender Cluster gewinnt
    clusters: dict[str, list[str]] = {}  # canonical -> [varianten]
    name_to_cluster: dict[str, str] = {}
    canonical_normalized: dict[str, str] = {}  # canonical -> normalized form

    for original_name in unique_names:
        norm = normalized[original_name]
        if not norm:
            clusters[original_name] = [original_name]
            name_to_cluster[original_name] = original_name
            continue

        # Suche passenden existierenden Cluster
        best_match = None
        best_score = 0

        for canonical, canon_norm in canonical_normalized.items():
            score = fuzz.token_sort_ratio(norm, canon_norm)
            if score >= threshold and score > best_score:
                best_match = canonical
                best_score = score

        if best_match is not None:
            clusters[best_match].append(original_name)
            name_to_cluster[original_name] = best_match
        else:
            clusters[original_name] = [original_name]
            name_to_cluster[original_name] = original_name
            canonical_normalized[original_name] = norm

    # Mapping fuer alle Namen (inkl. Duplikate in der Eingabe)
    full_mapping = {}
    for name in names:
        if name in name_to_cluster:
            full_mapping[name] = name_to_cluster[name]
        else:
            full_mapping[name] = name

    return ClusterResult(
        clusters=clusters,
        name_to_cluster=full_mapping,
        n_input=len(unique_names),
        n_clusters=len(clusters),
    )
