# V6 — Verifikation: "313 single-record strata, holding 9 of the 46 placeholder records"

**Rolle:** unabhaengiger Claim-Checker (paper-cos VERIFY, STRICT). Nur Claim + Code/Daten
gelesen, keine Manuskript-/Letter-/Review-Dateien.

**Hinweis zur Ablage:** Der Auftrag verlangte Ablage im Haupt-Checkout
(`C:/Users/stefa/Documents/Claude Code Test/osint vergabe/runs/...`). Diese Session laeuft
technisch in einem isolierten Git-Worktree
(`.claude/worktrees/wizardly-roentgen-95b496/`); der Write-Tool-Schutz verweigert Schreiben
ausserhalb des Worktrees. Datei liegt daher hier im Worktree unter demselben relativen
Pfad — vor Verwendung ggf. in den Haupt-Checkout kopieren.

## Claim (§4.6)

> "313 single-record strata, holding 9 of the 46 placeholder records [that sit in the
> original open-procedure top 50], could not be permuted and stay anchored to their
> observed values."

## Evidenz / Rekonstruktion

Repo `C:/Users/stefa/Documents/Claude Code Test/osint vergabe`, Python 3.14 + pandas,
Skript-Funktionen importiert via `sys.path.insert(0, repo)`:

- `scripts/analysis/top50_indicator_breakdown.py` — `join_scores_with_metadata`,
  `select_top_n_open_procedure`, `is_placeholder` → liefert die 46 Top-50-Platzhalter-IDs
  (`ID_NOTICE_CAN`).
- `scripts/analysis/ph_top50_permutation_null.py` — `prepare_open_procedure`,
  `strata_summary`, `STRATUM_COL`, `PH_COL`, `MIN_STRATUM_SIZE` → baut exakt dieselbe
  Strata-Zuordnung (`cpv_div` × `cohort` × `missing_pattern`) wie das Ergebnisartefakt
  `runs/P1-R2-measurements-2026-09-09/b11b_permutation_null.json`.
- Daten: `data/processed/integrity_scores_v1.1.parquet` +
  `data/processed/ted_cpv45_de_2018_2023_clean.parquet`.

Reproduktions-Check: Top-50-Selektion (v1.1-Composite, Open Procedure) liefert exakt 46
Platzhalter (Paper Z.182, EXPECTED_PH_IN_TOP50) — bestaetigt.

## Ergebnis

```
strata_summary (gesamtes Open-Procedure-Universum, n=93.619, 1.998 Strata):
  n_strata_below_min (Singleton-Strata, Groesse < 2): 313
  n_records_unpermuted:                                313
  n_placeholder_unpermuted (Platzhalter in Singleton-Strata, GESAMTES Universum): 9

(a) Von den 46 Top-50-Platzhaltern: wie viele in Singleton-Strata?        0
(b) Platzhalter-Records insgesamt in Singleton-Strata (Soll-Reproduktion): 9
(c) Schnittmenge (a) ∩ (b):                                                0

Stratum-Groessen der 46 Top-50-Platzhalter: min 19, p25 184.75, median 344.5,
p75 559.25, max 867 (mean 376.2). Keiner der 46 liegt in einem Stratum mit
Groesse < 2; keiner liegt auch nur annaehernd in Naehe der Singleton-Schwelle.
```

`singleton_46_ids` (leer) ⊆ `singleton_ph_ids` (9 IDs) — die Teilmengenbeziehung stimmt
formal, aber trivial: die 46-Top-50-Menge traegt **keinen einzigen** der 9 Records bei.

## Status: **REFUTES**

Der Claim behauptet eine Schnittmenge von 9 zwischen "313 Singleton-Strata-Platzhaltern"
und "den 46 Top-50-Platzhaltern". Die tatsaechliche Schnittmenge ist **0**. Die 9
Platzhalter-Records, die in Singleton-Strata unpermutiert bleiben, sind ein voellig
disjunktes Set aus dem GESAMTEN Open-Procedure-Universum (93.619 Notices) — keiner davon
gehoert zu den 46 Records, die im Paper als Top-50-Befund (§4.6, Z.182) diskutiert werden.
Die 46 Top-50-Platzhalter sitzen alle in vergleichsweise grossen Strata (min. Groesse 19),
weit oberhalb der Singleton-Schwelle.

Die Vorbefund-Vermutung war korrekt: `n_placeholder_unpermuted = 9` zaehlt Platzhalter in
Singleton-Strata ueber das GESAMTE Universum, nicht die Schnittmenge mit den 46
Top-50-Platzhaltern.

## Formulierungsvorschlag

Der Satz darf die Zahl 9 nicht als Teilmenge der 46 praesentieren. Zwei sachlich korrekte
Alternativen:

1. Getrennt berichten (empfohlen, da inhaltlich das ist, was das Skript tatsaechlich misst):
   > "313 single-record strata could not be permuted and stay anchored to their observed
   > values; nine of these unpermutable records are themselves placeholders (none of them
   > among the 46 top-50 placeholder records)."

2. Falls im Kontext nur die Robustheit der Top-50-46-Platzhalter gegenueber der
   Permutation gemeint war: explizit feststellen, dass **keiner** der 46 betroffen ist:
   > "313 single-record strata could not be permuted; none of the 46 top-50 placeholder
   > records fall into a single-record stratum (all sit in strata of size ≥ 19), so the
   > permutation test's structural limitation does not touch the headline finding."

**Nicht verwendbar** ist jede Formulierung der Form "9 of the 46 …" oder "holding nine
placeholder records (k of them among the 46) …" mit k > 0 — belegt ist k = 0.
