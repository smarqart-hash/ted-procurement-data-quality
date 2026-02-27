# Ergebnisse: H4/H2 Vertiefung + DOeE Temporal-Extension

> **Datum:** 2026-02-27
> **Datenbasis:** TED 88.462 (mit PH) / 74.347 (ohne PH) + DOeE 14 Monate (156.619 CPV-45)
> **Methodik:** CEM, PSM (3 Caliper), Subgroup-Analyse, Interaktions-Analyse, Temporal-Trend

---

## 1. H4 Bietergemeinschaften — Drei Matching-Methoden

### Methodenvergleich

| Methode | ATE (mit PH) | ATE (ohne PH) | Match-Rate | Cohen's d |
|---------|-------------|---------------|------------|-----------|
| Naive | -1.943 | -0.917 | 100% | -0.085 / -0.278 |
| CEM | -0.446 | -0.260 | 4.5% / 3.9% | — |
| PSM (0.2) | -0.886 | -0.648 | 1.3% | -0.279 / -0.220 |

### Interpretation

1. **Confounder bestaetigt:** Alle drei Methoden zeigen massive Reduktion gegenueber Naive
   - CEM: 77% Reduktion (mit PH), 72% (ohne PH)
   - PSM: 54% Reduktion (mit PH), 29% (ohne PH)
2. **PSM liegt zwischen Naive und CEM** — weniger restriktive Confounder-Kontrolle
3. **Platzhalter-Sensitivitaet:** Ohne PH sind alle Schaetzer kleiner
   - CEM: -0.446 → -0.260 (42% Reduktion)
   - PSM: -0.886 → -0.648 (27% Reduktion)
4. **Conclusion STABIL:** Egal welche Methode, der Effekt bleibt negativ und < 1.0

### PSM Caliper-Sensitivitaet

| Caliper | ATE (mit PH) | n_matched | ATE (ohne PH) | n_matched |
|---------|-------------|-----------|---------------|-----------|
| 0.1 | -0.884 | 1.138 | -0.648 | 942 |
| 0.2 | -0.886 | 1.140 | -0.648 | 944 |
| 0.5 | -0.886 | 1.140 | -0.647 | 946 |

**Extrem stabil** — Caliper greift kaum, Matches sind eng genug.

### Subgroup-Effekte (VALUE_EURO-Quartile)

| Quartil | Range | n_treated | mean_diff | Cohen's d | p_corrected |
|---------|-------|-----------|-----------|-----------|-------------|
| Q0 | 100–124k | 15 | -1.438 | -0.433 | 0.526 |
| Q1 | 124k–319k | 13 | +0.516 | +0.141 | 1.000 |
| Q2 | 319k–980k | 30 | -0.458 | -0.133 | 0.875 |
| Q3 | >980k | 494 | -0.674 | -0.217 | **0.000003** |

**Kernbefund:** 89% der Bietergemeinschaften (494/552) konzentrieren sich in Q3 (>980k EUR).
Nur Q3 ist nach Bonferroni signifikant (p=0.000003, d=-0.217 = small-medium effect).

**Complexity-Hypothese bestaetigt:** Bietergemeinschaften bilden sich bei Grossauftraegen,
wo ohnehin weniger Bieter teilnehmen koennen. Der Effekt in Q3 ist real aber moderat.

---

## 2. H2 Vergabekriterium — Self-Selection entlarvt

### CRIT_CODE x TOP_TYPE Interaktion

| Gruppe | n | Mean Offers | Single-Bidder-Rate |
|--------|---|-------------|-------------------|
| L_NIC | 1.115 | 2.61 | 37.6% |
| L_OPE | 84.189 | 6.15 | 9.7% |
| M_NIC | 804 | 5.10 | 27.2% |
| M_OPE | 3.446 | 4.73 | 11.3% |

Kruskal-Wallis p ≈ 0 (hochsignifikant). Alle 6 Paarvergleiche Bonferroni-signifikant.

**Kernbefund:** Die Verfahrensart (OPE vs NIC) dominiert den Effekt.
L_OPE hat die MEISTEN Angebote (6.15), L_NIC die wenigsten (2.61).
Das Vergabekriterium allein erklaert wenig — es ist die Kombination.

### Temporaler Trend

L-Anteil stabil bei ~95% ueber 2018–2023. **Kein Trend** (Spearman rho=0.143, p=0.787).
Die Kriterienwahl hat sich nicht veraendert — auch nicht durch COVID.

### PSM-Matching (L vs M)

| Caliper | ATE | n_matched | Match-Rate | Cohen's d |
|---------|-----|-----------|------------|-----------|
| 0.1 | +0.179 | 6.444 | 7.0% | **0.008** |
| 0.2 | +0.179 | 6.444 | 7.0% | **0.008** |

**Effekt verschwindet nach Matching.** Der naive Unterschied (L: 6.15 vs M: 4.73 bei OPE)
ist Self-Selection: L und M werden fuer VERSCHIEDENE Auftragstypen gewaehlt.
Nach Confounder-Kontrolle: ATE = +0.18, d = 0.008 = **negligible**.

**H2 Conclusion: Kein kausaler Effekt.** Die Kriterienwahl korreliert mit Wettbewerb,
verursacht ihn aber nicht. Auftragscharakteristiken bestimmen sowohl Kriterium als auch Bieterfeld.

---

## 3. DOeE Temporal-Extension

### PH-Rate-Trend (14 Monate, CPV 45)

| Monat | CPV-45 | Mit Wert | Platzhalter | PH-Rate |
|-------|--------|----------|-------------|---------|
| 2023-11 | 8.943 | 419 | 7 | 1.7% |
| 2024-01 | 10.018 | 659 | 53 | 8.0% |
| 2024-06 | 12.688 | 816 | 97 | 11.9% |
| 2024-10 | 11.934 | 1.194 | 209 | **17.5%** |
| 2024-12 | 9.987 | 1.211 | 174 | 14.4% |

**Spearman rho = 0.859, p = 0.00008** — hochsignifikant steigender Trend.
Slope: +0.97 Prozentpunkte pro Monat.

**eForms loest das Problem nicht.** Die PH-Rate in DOeE (eForms-DE ab Okt 2023)
steigt von 1.7% auf 14.4% in 14 Monaten. Neue Software, altes Problem.

### H4-Replikation in DOeE

| Metrik | Wert |
|--------|------|
| Bietergemeinschaften (>1 Winner) | 7 |
| Einzel-Winner | 364 |
| Mean Offers Gruppe | 5.0 |
| Mean Offers Einzel | 4.9 |
| Mann-Whitney p | 0.688 |
| Cohen's d | 0.028 |

**Nicht belastbar.** 7 Bietergemeinschaften sind zu wenig fuer eine statistische Aussage.
Die DOeE-Daten (14 Monate ab Okt 2023) enthalten zu wenige CPV-45-Zuschlaege mit
>1 Winner fuer eine H4-Replikation.

---

## 4. Synthese fuer Paper

### Was sich aendert

| Finding | Vorher | Nachher |
|---------|--------|---------|
| H4 (Bietergemeinschaften) | CEM-ATE -0.446 (1 Methode) | 3 Methoden konvergieren, Q3-Subgroup bestaetigt Complexity-Hypothese |
| H2 (Vergabekriterium) | Medium effect (Chi², deskriptiv) | **Kein kausaler Effekt** (PSM d=0.008, Self-Selection) |
| DOeE PH-Trend | 6 Monate, ansteigend | 14 Monate, rho=0.859, eForms widerlegt |

### Paper-relevante Kernaussagen

1. **Kaskade bestaetigt:** Platzhalter kontaminieren Scoring — PSM-Sensitivitaet zeigt 27-42% Effektverzerrung
2. **eForms widerlegt:** PH-Rate steigt in DOeE trotz neuer Software (1.7% → 14.4%)
3. **H4 robust:** Drei Methoden konvergieren, Complexity-Hypothese (Q3) bestaetigt
4. **H2 entkraeftet:** Self-Selection, kein kausaler Effekt — kann aus Paper-Fokus entfernt werden
5. **DOeE als Upstream-Validierung:** PH existieren in beiden Systemen, Problem ist systemisch

### Offene Punkte

- Manuelle Validierung: 20 Lead-Paare + 20 OPE-Anomalien (naechster Schritt)
- ER-Validierung: Auto-Precision 93%, manuelle Pruefung noch offen
- Paper-Outline kann jetzt erstellt werden
