# ORIENT-Inventory — P1-R2 (Text-Block Cluster B + C, Minor Revision DAP-2026-0083.R1)

Datum: 2026-09-10 · Modus: STRICT (VERIFY/REVIEW in separaten Subagenten)

## Frage des Blocks
Antwort auf Reviewer 3 (ind_5-Zwangslaeufigkeit / Composite-Spezifikation; CRI-Mehrwert / externe
Validitaet) als Manuskripttext: §4.6 Umbau, §4.9 neu, §4.8 Ergaenzung, §3.3/§5.3/§5.5/§6 Saetze.

## Vorhandenes im eigenen Korpus
- Manuskript `paper/draft.md` (R1-Stand): §3.3 Z.80-113 (Composite = skipna-Mittel, Z.82), §4.6 Z.180-188
  (92%-Befund, "1 von 46 ohne ind_5" Z.184 — MUSS korrigiert werden, 6er traegt ind_6), §4.7 Z.190-202
  (Rank-Robustness, ind_4-Kollaps, within-buyer d=0,937), §4.8 Z.204-214 (CRI-Proxy, Tab.12/13),
  §5.5 Z.268 ("existing systems exposed wherever they ingest" — MUSS korrigiert werden), §6.
- Mess-Artefakte (alle committet, 3a89a81 + 6106d4a): `runs/P1-R2-measurements-2026-09-09/`
  b11 (wertfreier Rang), b11b (Permutationsnull), b12 (Composite-Varianten), c1 (CRI-Konvergenz),
  c1b (Shapley), c1c (OpenTender-Benchmark + Platzhalter-Ingestion). JSON = Ableitungs-Artefakte.
- Reviews: `runs/P1-R2-plan-review-2026-09-09/review-codex-reviewer-datapolicy.md`,
  `runs/P1-R2-measurements-2026-09-09/review-codex-measurements.md` (Sprachdisziplin-Befunde 2/3/4/5).
- Plan: `docs/plans/2026-09-09-minor-revision-r2-plan.md` (§6b Messergebnisse, §6 Entscheidungen).
- Domaenen-Wissen: `docs/research/2026-03-01-digiwhist-indikatoren-faktencheck.md` (DIGIWHIST-Plugins,
  LotCostOverrun nutzt bidPrice/estimatedPrice — Wert-Input existiert im Code, aber nicht im DE-Export
  als CALCULATED), `docs/research/2026-03-01-digiwhist-opentender-analyse.md`;
  companion wiki `a-vergabe-analytics.md` (CRI gleichgewichtet, OpenTender CC BY-NC-SA).
- Zitierte Literatur bereits im Paper: Fazekas & Kocsis 2020 (Z.318), Fazekas et al. 2016 (Z.320),
  OCP Red Flags 2024 (Z.332), Csáki & Prier 2018 (Z.306), Prier et al. 2018 (Z.336).
  Citation-Audit R1: `docs/review/2026-06-04-citation-audit-open-items.md` (0 offen).

## Luecke ("das ist neu")
Keine der Messungen b11–c1c war im Manuskript; der OpenTender-Ingestion-Befund widerspricht §5.5 Z.268.
Kein Duplikat eines bereits beantworteten Blocks → weiter zu BRIEF.
