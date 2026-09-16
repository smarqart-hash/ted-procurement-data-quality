# Reproduktionslaeufe der Score-Dateien (Public-Sync, 2026-09-16)

Anlass: Codex-HOLD Punkt 2 ("v1.1-Eingabe nicht reproduzierbar"). Neue CLI `compute_scores.py --config/--exclude-placeholders/--entity-mapping/--output`.
Vergleich jeweils gegen das archivierte Parquet in `data/processed/` (Basis aller Manuskriptzahlen), Join ueber ID_NOTICE_CAN, alle Zeilen gematcht.

| Lauf | Entity Resolution | ind_1/2/3/5 | ind_4 diff rows | ind_6 diff rows | ind_8 diff rows | Composite Spearman | OPE-Top-50: PH / ind_6 mean / max |
|---|---|---|---|---|---|---|---|
| without_ph, Re-Clustering auf Teilmenge | resolve_scoring_entities | exakt | 1,618 (2.2 %) | 810 (1.1 %) | 188 (0.3 %) | 0.9939 | – |
| **without_ph, festes Gesamtdaten-Mapping** | apply_entity_mapping | exakt | **0** | **0** | **0** | **1.0 (bit-identisch)** | – |
| v1.1, frisches Clustering | resolve_scoring_entities | exakt | 2,017 (2.1 %) | 1,887 (1.9 %) | 352 (0.4 %) | 0.9943 | 46 / 0.1444 / 0.9901 (archiviert: 46 / 0.1256 / 0.9901; Top-50-Overlap 49/50) |
| v1.1, festes Mapping | apply_entity_mapping | exakt | 1,831 (1.9 %) | 1,284 (1.3 %) | 281 (0.3 %) | 0.9949 | 46 / 0.0944 / 0.9309 |
| v1.2 (Default), frisches Clustering | resolve_scoring_entities | exakt | 1,654 (1.7 %) | 784 (0.8 %) | 485 (0.5 %) | 0.9946 (Composite diff rows 2,899 = 2.9 %) | – |

Ursache: `scripts/utils/entity_resolution.cluster_names` iterierte ueber `list(set(names))`; die Merge-Reihenfolge in Stufe 2 (rapidfuzz token_sort_ratio, threshold 85) haengt damit vom Python-Hash-Seed des Laufs ab. Die archivierten v1.1-/v1.2-Dateien sind Realisierungen dieses Zufalls; die archivierte without_ph-Datei wurde in Notebook 09 mit dem festen Mapping erzeugt und ist deshalb exakt reproduzierbar.

Konsequenzen (umgesetzt):
1. `cluster_names`: `sorted(set(names))` → kuenftige Laeufe deterministisch (tests/utils + tests/scoring 119/119 gruen). Reproduziert NICHT die alte Realisierung.
2. Eingefrorene Artefakte ins Replikationspaket: `integrity_scores.parquet`, `integrity_scores_v1.1.parquet`, `integrity_scores_without_ph.parquet`, `entity_mapping_buyers.parquet`, `entity_mapping_suppliers.parquet` (zusammen ~10 MB; Organisationsnamen aus oeffentlichen TED-Daten) mit SHA-256 in `data/checksums.sha256`.
3. Manuskript §5.5: Limitation benannt (entity-basierte Indikatoren realisierungsabhaengig; 46/50 und die vier entity-unabhaengigen Indikatoren in jedem Lauf identisch; Score-Dateien archiviert). §4.5-Zahlen 0.126/0.990 als Werte der archivierten v1.1-Scores qualifiziert.

Zusammenfassung fuer die Manuskript-Limitation (§5.5): entity-unabhaengige Indikatoren in allen vier Laeufen exakt; entity-basierte Indikatoren je Indikator fuer 98.0–99.7 % der Notices identisch (Composite fuer 95.8–97.1 %); Composite-Spearman 0.9943–0.9949 ("≥ 0.994"); 46/50 Platzhalter in der OPE-Top-50 in allen v1.1-Realisierungen (archiviert, frisch, Mapping). Formulierung im Text: "entity-based indicators for 96–99% of notices" (konservativ: untere Grenze aus dem Composite, obere aus ind_8).

## Nachtrag: redigierte Mappings (2026-09-16, dritte Public-Sync-Runde)
Die Mapping-Dateien enthielten Kontaktdaten aus TED-Namensfeldern (Buyers: 29 Namen mit E-Mail/Telefon/Kontaktperson, Suppliers: 8). Veroeffentlicht werden deterministisch redigierte Fassungen (`scripts/utils/redact_contacts.py`, `scripts/etl/publish_entity_mappings.py`): `<email>`, `<phone>`, `<contact>`; Kontaktreste 0/0. Label-Kollisionen (1/1) per canonical_id-Suffix eindeutig gehalten; je ein redigierter Schluessel war mehrdeutig (Buyers 2 Zeilen, Suppliers 4 Zeilen) und wurde entfernt (Lookup faellt auf den Originalnamen zurueck). `apply_entity_mapping` redigiert den Eingangsnamen vor dem Lookup.
Partitionstest voll vs. redigiert auf dem Clean-Datensatz: Supplier-Cluster identisch; Buyer-Cluster fuer 36 Lot-Zeilen / 36 Notices eines Auftraggebers (Landkreis Muehldorf a. Inn, zwei Namensvarianten mit unterschiedlicher Kontaktperson) abweichend.
`compute_scores.py --exclude-placeholders` mit dem redigierten Mapping gegen `integrity_scores_without_ph.parquet`: **bit-identisch** (0 abweichende Zeilen, Spearman 1.0) — die 36 Notices fallen auf ausgeschlossene Records. Vollmappings bleiben lokal als `entity_mapping_*_full.parquet` (ignoriert). Tests utils/scoring/deepdive/rank_impact 190/190.
