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
    """Clustert eine Liste von Namen per Normalisierung + Fuzzy-Matching.

    Zweistufig fuer Performance:
    1. Exakte Gruppierung nach normalisiertem Namen (O(n), schnell)
    2. Optional: Fuzzy-Matching zwischen Gruppen (nur wenn threshold < 100)

    Args:
        names: Liste von Original-Namen
        threshold: Mindest-Aehnlichkeit fuer Cluster (0-100)

    Returns:
        ClusterResult mit Cluster-Zuordnung
    """
    # Sortiert statt set-Reihenfolge: die Merge-Reihenfolge in Stufe 2 haengt sonst vom
    # Python-Hash-Seed ab und das Clustering ist nicht lauf-uebergreifend reproduzierbar.
    unique_names = sorted(set(names))
    normalized = {name: normalize_name(name) for name in unique_names}

    # Stufe 1: Exakte Gruppierung nach normalisiertem Namen
    norm_groups: dict[str, list[str]] = {}
    for original_name in unique_names:
        norm = normalized[original_name]
        key = norm if norm else f"__empty_{original_name}"
        if key not in norm_groups:
            norm_groups[key] = []
        norm_groups[key].append(original_name)

    # Stufe 2: Fuzzy-Merge naher Gruppen (nur bei threshold < 100)
    if threshold < 100:
        from rapidfuzz import process as rfprocess

        norm_keys = list(norm_groups.keys())
        merged = [False] * len(norm_keys)
        merge_target: dict[int, int] = {}  # src_idx -> target_idx

        for i, key in enumerate(norm_keys):
            if merged[i] or key.startswith("__empty_"):
                continue
            # Suche aehnliche Gruppen unter den noch nicht gemergten
            candidates = [
                (j, norm_keys[j])
                for j in range(i + 1, len(norm_keys))
                if not merged[j] and not norm_keys[j].startswith("__empty_")
            ]
            if not candidates:
                continue
            candidate_strs = [c[1] for c in candidates]
            matches = rfprocess.extract(
                key,
                candidate_strs,
                scorer=fuzz.token_sort_ratio,
                score_cutoff=threshold,
                limit=None,
            )
            for match_str, score, match_idx in matches:
                real_idx = candidates[match_idx][0]
                if not merged[real_idx]:
                    merge_target[real_idx] = i
                    merged[real_idx] = True

        # Merges ausfuehren
        final_groups: dict[str, list[str]] = {}
        for i, key in enumerate(norm_keys):
            if i in merge_target:
                target_key = norm_keys[merge_target[i]]
                if target_key not in final_groups:
                    final_groups[target_key] = []
                final_groups[target_key].extend(norm_groups[key])
            elif not merged[i]:
                if key not in final_groups:
                    final_groups[key] = []
                final_groups[key].extend(norm_groups[key])
    else:
        final_groups = norm_groups

    # Cluster aufbauen: erster Name der Gruppe = canonical
    clusters: dict[str, list[str]] = {}
    name_to_cluster: dict[str, str] = {}

    for _norm_key, group_names in final_groups.items():
        canonical = group_names[0]
        clusters[canonical] = group_names
        for name in group_names:
            name_to_cluster[name] = canonical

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
