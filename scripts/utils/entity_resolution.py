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

    Nutzt rapidfuzz.process.extractOne fuer schnelle C-optimierte Suche.
    Greedy-Algorithmus: erster passender Cluster gewinnt.

    Args:
        names: Liste von Original-Namen
        threshold: Mindest-Aehnlichkeit fuer Cluster (0-100)

    Returns:
        ClusterResult mit Cluster-Zuordnung
    """
    from rapidfuzz import process as rfprocess

    unique_names = list(set(names))
    normalized = {name: normalize_name(name) for name in unique_names}

    clusters: dict[str, list[str]] = {}
    name_to_cluster: dict[str, str] = {}
    # Liste der kanonischen normalisierten Namen (fuer extractOne)
    canonical_list: list[str] = []  # normalized forms
    canonical_originals: list[str] = []  # original names

    for original_name in unique_names:
        norm = normalized[original_name]
        if not norm:
            clusters[original_name] = [original_name]
            name_to_cluster[original_name] = original_name
            continue

        # Suche besten Match in existierenden Clustern (C-optimiert)
        best_match = None
        if canonical_list:
            result = rfprocess.extractOne(
                norm,
                canonical_list,
                scorer=fuzz.token_sort_ratio,
                score_cutoff=threshold,
            )
            if result is not None:
                _, score, idx = result
                best_match = canonical_originals[idx]

        if best_match is not None:
            clusters[best_match].append(original_name)
            name_to_cluster[original_name] = best_match
        else:
            clusters[original_name] = [original_name]
            name_to_cluster[original_name] = original_name
            canonical_list.append(norm)
            canonical_originals.append(original_name)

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
