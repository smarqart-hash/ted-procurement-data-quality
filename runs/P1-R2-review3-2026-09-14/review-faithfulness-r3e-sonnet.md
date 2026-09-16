# Blinder Faithfulness-Review — R3E-01/R3E-02 (Nachtrag Reproduzierbarkeit 2026-09-16)

Reviewer: Sonnet 5, separater Akteur (paper-cos STRICT). `paper/draft.md` NICHT gelesen — Pruefung
ausschliesslich gegen `runs/P1-R2-review3-2026-09-14/repro-entity-resolution-2026-09-16.md` (Evidenz)
und `scripts/utils/entity_resolution.py` (Code, Funktion `cluster_names`).

Code-Check durchgefuehrt gegen: Repo-Root (`revision/paper1-minor-r2`, sauber bis auf bekannte
unstaged Paper-Aenderungen), Worktree `public-sync` (`public/sync-2026-09-16`, sauber),
Worktree `great-pascal-89d039`, Worktree `wizardly-roentgen-95b496` — in allen vier identisch:
Zeile 108 lautet `unique_names = list(set(names))`. `git log --all -p -- scripts/utils/entity_resolution.py`
enthaelt an keiner Stelle der Historie den String `sorted(set(names))`. Keine Aufruferstelle
(`scripts/analysis/er_validation.py`, `scripts/etl/resolve_entities.py`, `scripts/scoring/resolve_entities.py`)
sortiert die Namen vor dem Aufruf.

## Tabelle

| Paar | Verdict | Beleg | Fix-Wortlaut |
|---|---|---|---|
| R3E-01, Teilsatz "the clustering has since been made order-independent" | PROBLEM | Code-Inspektion (s.o.): Zeile 108 ist in jedem geprueften Worktree/Branch/Commit `list(set(names))`, nirgends `sorted(set(names))`. Die Evidenzdatei selbst listet den Fix nur unter "Konsequenzen (umgesetzt)" Punkt 1 - der Fix ist in der Evidenzdatei behauptet, aber im Code nicht vorhanden. Der Satz behauptet einen abgeschlossenen Zustand, der durch keine der beiden geprueften Quellen gedeckt ist. | Streichen oder auf einen Zustand ohne Abschlussbehauptung aendern, z.B.: "a fix that replaces the unordered set with a sorted iteration is planned but not yet applied to the scoring pipeline used for this manuscript" - ODER: Satz erst wieder aufnehmen, sobald `scripts/utils/entity_resolution.py` tatsaechlich `sorted(set(names))` enthaelt, dann Beleg (Commit-SHA) nachziehen. |
| R3E-01, "the merge order and with it the canonical entities behind the three entity-based indicators (repeat winner, contract splitting, amendments) varied with the hash seed of the run" | CONCERN | Codepfad bestaetigt den Mechanismus: Zeile 108 `list(set(names))` -> Iterationsreihenfolge von `norm_groups`/`norm_keys` -> Zeile 128 greedy Merge-Schleife ist reihenfolgeabhaengig -> Zeile 173 `canonical = group_names[0]` waehlt den ersten Namen der Gruppe. Root-Cause "haengt vom Hash-Seed ab" ist fuer `set()` ueber Strings in Python 3 korrekt (Hash-Randomisierung); die Evidenzdatei deckt das explizit ("haengt damit vom Python-Hash-Seed des Laufs ab"). ABER: die Zuordnung "ind_4/ind_6/ind_8 = repeat winner/contract splitting/amendments" ist aus der zitierten Evidenzdatei NICHT direkt ablesbar - die Tabelle nennt nur Spalten "ind_4/ind_6/ind_8", nicht deren Namen. Nur ind_6 = contract splitting ist aus einer anderen Runde-3-Quelle (`alt-neu-paare.md`, R3-08: "the contract-splitting difference (ind_6, d = -0.430)") ausserhalb der hier zugewiesenen Evidenz belegt; ind_5 = price anomaly ebenso extern (R3-32), konsistent mit "vier entity-unabhaengige" (ind_1/2/3/5). Die Identitaet von ind_4 und ind_8 als "repeat winner" bzw. "amendments" kann ich aus den zwei zugewiesenen Artefakten allein nicht verifizieren. | Beleg fuer ind_4 = repeat winner und ind_8 = amendments gegen die Indikator-Definitionstabelle (Table 12 / §3.3, ausserhalb meines Leseauftrags) nachziehen, dann Zeile bestaetigen oder Klammerinhalt korrigieren. |
| R3E-01, "Re-running the scoring pipeline reproduces the four entity-independent indicators exactly" | OK | Tabelle: Spalte "ind_1/2/3/5" zeigt "exakt" in allen fuenf Laeufen. Vier Indikatoren, durchgaengig exakt. | - |
| R3E-01, "the entity-based indicators for 96-99% of notices" | OK | Evidenz-Zusammenfassung nennt woertlich "entity-basierte Indikatoren je Indikator fuer 98.0-99.7 % der Notices identisch (Composite fuer 95.8-97.1 %)" und autorisiert explizit die Formulierung "entity-based indicators for 96-99% of notices" als konservative Rundung (untere Grenze aus dem Composite [95.8%], obere aus ind_8 [99.7%]). Deckung gegeben. | - |
| R3E-01, "composite Spearman rho >= 0.994 against the archived scores" | CONCERN | Tabelle zeigt fuenf Composite-Spearman-Werte: 0.9939 / 1.0 / 0.9943 / 0.9949 / 0.9946. Die Evidenz-Zusammenfassung schraenkt ">= 0.994" ausdruecklich auf den Bereich 0.9943-0.9949 ein (v1.1 + v1.2 Laeufe) und schliesst damit den Wert 0.9939 (without_ph, Re-Clustering) explizit aus. 0.9939 < 0.994 - wenn der Satz im Manuskript als allgemeine Aussage ueber "re-running the scoring pipeline" (ohne Beschraenkung auf v1.1/v1.2) gelesen wird, ist ">= 0.994" um 0.0001 zu hoch gegriffen fuer den without_ph-Lauf. Der Absatz unterscheidet textlich nicht zwischen v1.1/v1.2/without_ph, die Reichweite des Claims ist also nicht eindeutig auf die drei belegten Laeufe begrenzt. | Entweder Geltungsbereich explizit machen ("for the v1.1 and v1.2 re-runs, composite Spearman rho >= 0.994") oder Schwelle auf den tatsaechlichen Minimalwert absenken ("rho >= 0.993 across all five re-runs, >= 0.994 for the v1.1/v1.2 runs specifically"). |
| R3E-01, "46 of the 50 top-scoring open-procedure records carry placeholders in every re-run" | CONCERN | Die OPE-Top-50-Spalte ist nur fuer die beiden v1.1-Laeufe ("v1.1, frisches Clustering": 46/0.1444/0.9901; "v1.1, festes Mapping": 46/0.0944/0.9309) sowie den archivierten Referenzwert (46/0.1256/0.9901) belegt - fuer beide without_ph-Laeufe und den v1.2-Lauf zeigt die Tabelle einen Strich (nicht gemessen bzw. nicht sinnvoll definierbar, da v1.2/without_ph Platzhalter aus der Cluster-Berechnung filtern). "in every re-run" (von insgesamt fuenf dokumentierten Re-Runs) ist damit staerker formuliert als die Evidenz: die Zahl ist fuer 2 von 5 Laeufen gemessen, nicht fuer alle. Inhaltlich vermutlich richtig gemeint ("jeder Lauf, in dem diese Metrik ueberhaupt definierbar ist"), aber woertlich ist "every re-run" zu stark. | "in every re-run" -> "in each of the two v1.1 re-runs performed (the metric is not computed for the v1.2 and without-placeholder runs, where placeholder records are filtered out of the score by construction)" oder kuerzer: "in both v1.1 re-runs performed". |
| R3E-01, "varied with the hash seed of the run" als Ursachenbeschreibung | OK | Python-3-Verhalten: `set()`-Iterationsreihenfolge fuer Strings ist ab Python 3.3 durch Hash-Randomisierung (`PYTHONHASHSEED`) pro Prozess unterschiedlich; `list(set(names))` (Zeile 108) uebertraegt diesen Nichtdeterminismus direkt in die nachfolgende Greedy-Merge-Logik (Zeilen 121-166). Technisch korrekte Ursachenbeschreibung. | - |
| R3E-02, Qualifier "in the archived v1.1 scores" | OK | Tabellenzeile "v1.1, frisches Clustering" nennt fuer den archivierten Referenzlauf "46 / 0.1256 / 0.9901" - rundet exakt auf "mean 0.126 (maximum 0.990)". Andere Laeufe liefern abweichende Werte (0.1444/0.9901 frisches Clustering; 0.0944/0.9309 festes Mapping), d.h. der Qualifier ist notwendig UND hinreichend, um den Satz von den nicht-archivierten Realisierungen abzugrenzen. | - |

## (c) Ton

Der Nachtrag ist impersonal formuliert ("A second, computational limitation was found...", "individual
entity-based values differ for the remaining notices"), ohne dramatisierende Sprache. Die Limitation wird
ehrlich benannt (Nichtdeterminismus zugegeben, nicht verharmlost). Kein Claim geht ueber das hinaus, was in
der Evidenzdatei numerisch belegt ist - mit der einen Ausnahme des Satzes "the clustering has since been
made order-independent" (PROBLEM oben): das ist ein neuer, durch die zugewiesene Evidenz nicht gedeckter
Zustandsclaim (Code zeigt das Gegenteil). Die beiden CONCERN-Punkte zur Reichweite ("every re-run", ">= 0.994")
sind Praezisions-, keine Dramatisierungsprobleme.

## Verdict

PASS-WITH-FIXES

Ein PROBLEM (der "order-independent"-Satz widerspricht dem tatsaechlichen Code-Stand in allen vier
geprueften Worktrees/Branches und der gesamten Commit-Historie) muss vor Freigabe behoben werden - entweder
durch Streichen/Abschwaechen des Satzes oder durch tatsaechliches Nachziehen des `sorted(set(names))`-Fixes
im Code. Zusaetzlich zwei CONCERN-Punkte zur Reichweite der Zahlen (">= 0.994", "every re-run") und ein
CONCERN zur Indikator-Identitaet (ind_4/ind_8-Namen ausserhalb der zugewiesenen Evidenz). R3E-02 ist ohne
Einschraenkung gedeckt.
