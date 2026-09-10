# Viz-Coverage — P1-R2 Text-Block (Station 7 HARDEN, R4), 2026-09-10

Regel (Pattern R4): jeder darstellungs-wuerdige Befund ist visualisiert (Tabelle/Abbildung) ODER mit Begruendung
bewusst Prosa; jede erzeugte Tabelle ist E2E gegen ihr Ableitungs-Artefakt UND den Befund-Text geprueft UND als
gerendertes Bild angesehen.

## R4a — Darstellungs-Inventar

| Befund | Daten-Charakter | Umsetzung | Begruendung |
|---|---|---|---|
| B1.1 wertfreie Retention der 46 PH-Records ueber Budgets (Top-50/100/500/1%) | Mehr-Kategorien-Verteilung (4 Budgets × 2 Scores) | Table 9 Leave-one-out-Zeile (Text) + Prosa §4.6 | Bewusst keine eigene Tabelle/Grafik: 4 Zahlen + Median-Perzentil, in einem Satz lesbar; eigene Tabelle wuerde die 6er-Spalte (die der Text als nicht-wertfrei verwirft) gleichrangig praesentieren. Budget-Kurve als Grafik traegt nichts, was die 4 Zahlen nicht tragen (E2 Plan: "nur wenn Prosa nicht traegt"). |
| B1.1b Permutationsnull (4 Kenngroessen, beobachtet vs Null-Intervall) | Effektstaerke-Vergleich (beobachtet vs Null) | Prosa §4.6 ¶3 (3 Kenngroessen mit Intervall + p) | Alle Kenngroessen INNERHALB der Null → ein Null-Ergebnis; eine Grafik wuerde Haerte suggerieren, die der Text bewusst nicht beansprucht (Codex-R3-Linse: Null nicht als Beweis lesen). Vollstaendige Tabelle im Mess-Artefakt `b11b_permutation_null.md`. |
| B1.2 Composite-Varianten (b)(c)(d) × 2 Populationen × 5 Metriken | Mehr-Kategorien-Vergleich (30 Zellen) | **Table 15** | Tabelle Pflicht (>3 Zahlen). Grafik (z.B. Overlap-Balken) verworfen: Metriken heterogen (rho/tau/Overlaps), Populationen nicht zusammen darstellbar ohne die Codex-Warnung (P1 vs P2 isoliert Gewichtung nicht) zu verletzen. |
| C1/C1b interne Konvergenz + Shapley (4 Erweiterungen × rho/Top-5%) | Effektstaerke-Vergleich | Prosa §4.8 (i) (4 Shapley-rho-Werte + 1 Top-5%-Wert) | Bewusst Prosa: 5 Zahlen; eine Balkengrafik wuerde "Anteile" suggerieren (Codex-Messreview Befund 4: keine additiven Anteile). Spannen/min-max im Mess-Artefakt `c1b_shapley.md`. |
| C1c externer Benchmark: Komponentenpaare, Composites, Platzhalter-Ingestion | 3 Mehr-Kategorien-Bloecke (6 + 3 + 2 Zeilen) | **Table 14** (Panel A/B/C) | Tabelle Pflicht. Grafik verworfen: kappa/rho gemischt; Ingestion-Befund ist eine 2×5-Kontingenz, als Panel C direkt lesbar. |
| Z.184-Korrektur (6er 1/46 vs 5er 5/46) | Einzelvergleich | Table 9 Note + Prosa | 2 Zahlen mit Erklaerung; keine Grafik. |
| Bestehende Figures F1–F4 | – | unveraendert | Keine Aenderung an Figure-Daten oder -Captions in diesem Block (git diff: paper/figures/ unberuehrt). |

## R4b — E2E-Selbstcheck je Tabelle

### Table 14 (OpenTender-Benchmark) — Quelle `c1c_opentender_benchmark.json`
- Daten-Identitaet: Skript-Check (`E2E check Tables 14/15 cells against JSON`, 2026-09-10): jede Zelle Panel A (n, Agreement, κ, ρ je Paar; Advertisement/Multiple-valid-bids n), Panel B (3 × rho/tau/Top-1%/Top-5%, n = 82,579), Panel C (n, 97.8/0.0/0.0/96.5; 5.5/89.8/0.0/1.4), Notes (3,395/258; 70,139/0) per String-Assertion gegen JSON-Werte mit gleicher Rundung → **FAILS: none**. Nenner 13,862/68,382 (Caption) = `n_value_missing_calculated`. 72% = 62,946/87,318 CALCULATED (c1c md 72.1%).
- Summen/Achsen: n.a. (keine Anteile, die auf 100 % summieren; Panel-C-Spalten sind unabhaengige Anteile).
- Label↔Geometrie: Spaltenkoepfe = JSON-Felder (agreement, kappa, spearman_rho; top_1pct/top_5pct_overlap; share_final_price_null/equals/lt_100/value_missing_flag). Zeile "Single bid": Agreement/κ beziehen sich auf NUMBER_OFFERS = 1 (binaer), ρ auf ind_1 (graduiert) — in Caption und Zelle benannt (Codex-R3-Linse 3.2c).
- Text↔Tabelle: §4.8 (ii) κ 0.909/0.933/0.440, 3,395, ρ −0.03, 72%, rho 0.25–0.34, Top-5% 0.42–0.52 (= 0.419–0.517 aus Panel B) ✔; §4.8 (iii) 97.8/0.0/<100/96.5/1.4/89.8/13,862/68,382/14,276/70,139/96,814 ✔; §5.5 2,917 (c1c meta 2023 n_award_refs_unparsed) ✔.
- Qualifier-Treue: Caption traegt "Convergent validity against the published system computed on the same TED source, not ground truth" (C023) und die Lizenz-/Validierungs-Attribution.
- Reproduzierbarkeit: `python -m scripts.analysis.run_opentender_benchmark` → JSON → Tabelle (Werte manuell uebertragen, per Skript verifiziert).
- Visuelle Inspektion: PDF S. 30–31 gerendert (pypdfium2) und angesehen: drei Panels lesbar, Header korrekt, keine abgeschnittenen Zellen; Panel-Header-Zelle umbricht mehrzeilig (kosmetisch, akzeptiert).

### Table 15 (Composite-Varianten) — Quelle `b12_composite_variants.json`
- Daten-Identitaet: Skript-Check: 6 Zeilen × 5 Metriken (P1/P2), Top-1%-n 632/974, rho 0.028, 41/632 (6.5 %; 12.8 %) vs 5.4 %, effektive Gewichte 65.0/22.7/2.8/9.6 %, Selektion 63,268 (64.2 %) → **FAILS: none**.
- Summen/Achsen: effektive Gewichte 65.0+22.7+2.8+9.6 = 100.1 (Rundung) ✔.
- Label↔Geometrie: Variantenlabels (b)(c)(d) = spec_b/c/d; Population = P1_complete_case / P2_reliable_skipna.
- Text↔Tabelle: §4.9 ρ 0.901/63 %; 0.883/57 %; 0.34/0.922; 0.028; 6.5 %/5.4 %; 0.938/0.924/0.896; 14,379; 63,268/64.2 %; 10,533 ✔.
- Qualifier-Treue: Caption "sensitivity of the ranking to the specification, not evidence for any weighting"; P2-Caveat "weighting and missingness change together" (Codex-Messreview Befund 3/5).
- Reproduzierbarkeit: `python -m scripts.analysis.run_composite_spec_variants`.
- Visuelle Inspektion: PDF S. 32 gerendert und angesehen. **Defekt gefunden und behoben:** fpdf2 2.8.7 vererbte den zuletzt aktiven Font-Style (`<em>Notes:</em>` der Vortabelle) in alle Zellen → ganze Tabelle kursiv. Fix in `paper/build_pdf.py` (Font-Reset vor jeder `<table>`), Neubuild, Sichtkontrolle: aufrecht. Nebenbefund: Table 1 und uebrige Tabellen unveraendert korrekt.
- Bekannte Implementierungs-Caveat (VERIFY-DRAFT-Notiz): Top-k-Overlaps in b12 nutzen eingabereihenfolgeabhaengige Ties (nlargest); c1b belegt fuer C1-Overlaps max. Tie-Differenz 0.0004 (Top-5 %) / 0.0021 (Top-1 %). Fuer b12 nicht separat gemessen; bei 2–3 Dezimalen ohne Aussagerelevanz. Nicht im Text, im Harden-Decision als Restrisiko notiert.

### Table 9 (bestehend, Note erweitert) — Quelle `b11_valuefree_rank.json`
- Daten-Identitaet: budget_counts 5er {50:5, 100:14, 500:38, 1%:38}, 6er {50:1}; Median-Perzentil 99.8387 → 99.84 ✔.
- Text↔Tabelle: §4.6 ¶2 identisch ✔. Visuelle Inspektion PDF S. 27–28: Note lesbar.

## Verdict R4
- Darstellungs-Luecke: 0 (alle >3-Zahlen-Befunde als Tabelle; Prosa-Faelle begruendet).
- Grafik-Selbstcheck: 2 Tabellen E2E PASS, 1 Render-Defekt (kursiv) behoben und nachgeprueft.
- R4: **PASS**.
