# C1b — Reihenfolgeabhaengigkeit der C1-Zerlegung: Shapley-Attribution (DAP-2026-0083, R3.2c)

Datum: 2026-09-09 · Skript: `python -m scripts.analysis.run_cri_convergence_shapley`

**Anlass:** Codex-Review Befund 4 (review-codex-measurements.md): Die C1-Deltas sind reihenfolgeabhaengig und keine additiven Anteile; ind_6 ist rho-neutral, senkt aber den Top-5%-Overlap. Befund 1: Top-k-Overlaps in C1 sind eingabereihenfolgeabhaengig bei Bindungen.

**Grenze:** Wie C1 keine Validierung (konstruktionsbedingte Konvergenz). Shapley-Werte sind eine Attributionskonvention (Mittel ueber alle Reihenfolgen), keine kausalen und keine additiven Prozentanteile; nur ihre Summe ist per Konstruktion gleich der Gesamtdifferenz Kern -> Voll.

## Setup

- Lots (clean): 115,494; Notices nach aggregate_to_notice_level: 98,563
- Scores v1.2: 98,563 Notices, davon reliable: 97,406
- Inner Join (reliable): 97,406 Notices; Platzhalter-Notices im Join (B1-Konvention): 14,379
- Kern: ind_1, ind_2, ind_3; Erweiterungen: ind_8, ind_4, ind_6, ind_5; C1-Reihenfolge: ind_8 -> ind_4 -> ind_6 -> ind_5; umgekehrt: ind_5 -> ind_6 -> ind_4 -> ind_8
- Rueckpruefung gegen C1 (c1_cri_convergence.json, Sequenz in C1-Reihenfolge): max |Diff rho| = 0.000000001067, max |Diff Top-5%| = 0.000000000000
- Top-k-Overlap rank-min: |Top_a ∩ Top_b| / k mit rank(method='min') <= k; Top-Mengen koennen bei Bindungen an der Grenze groesser als k sein (Groessen in JSON).

## Population A: alle reliable Notices

n = 97,406 Notices; 16 Teilmengen.

### (a) Alle 16 Teilmengen (Composite = mean skipna(Kern + Teilmenge) vs. CRI-Proxy)

| Teilmenge | #Ind | Spearman rho | Kendall tau | Top-1% (C1) | Top-1% (rank-min) | Top-5% (C1) | Top-5% (rank-min) | Tie-Diff Top-5% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| core_3 | 3 | 0.9668 | 0.8653 | 0.691 | 0.693 | 0.853 | 0.853 | +0.0000 |
| core_3+ind_8 | 4 | 0.9692 | 0.8694 | 0.719 | 0.721 | 0.871 | 0.871 | +0.0004 |
| core_3+ind_4 | 4 | 0.7684 | 0.6223 | 0.572 | 0.574 | 0.605 | 0.605 | +0.0004 |
| core_3+ind_6 | 4 | 0.9490 | 0.8313 | 0.694 | 0.696 | 0.729 | 0.730 | +0.0004 |
| core_3+ind_5 | 4 | 0.8907 | 0.7302 | 0.637 | 0.638 | 0.675 | 0.675 | +0.0000 |
| core_3+ind_8+ind_4 | 5 | 0.7887 | 0.6329 | 0.580 | 0.582 | 0.557 | 0.557 | +0.0004 |
| core_3+ind_8+ind_6 | 5 | 0.9473 | 0.8279 | 0.680 | 0.682 | 0.711 | 0.711 | +0.0004 |
| core_3+ind_8+ind_5 | 5 | 0.8963 | 0.7408 | 0.580 | 0.581 | 0.665 | 0.665 | +0.0000 |
| core_3+ind_4+ind_6 | 5 | 0.7795 | 0.6170 | 0.533 | 0.533 | 0.537 | 0.537 | +0.0004 |
| core_3+ind_4+ind_5 | 5 | 0.7071 | 0.5452 | 0.560 | 0.561 | 0.597 | 0.597 | +0.0000 |
| core_3+ind_6+ind_5 | 5 | 0.8857 | 0.7269 | 0.595 | 0.597 | 0.649 | 0.649 | +0.0000 |
| core_3+ind_8+ind_4+ind_6 | 6 | 0.7881 | 0.6196 | 0.535 | 0.535 | 0.524 | 0.524 | +0.0004 |
| core_3+ind_8+ind_4+ind_5 | 6 | 0.7371 | 0.5660 | 0.574 | 0.575 | 0.579 | 0.579 | +0.0002 |
| core_3+ind_8+ind_6+ind_5 | 6 | 0.8834 | 0.7249 | 0.583 | 0.584 | 0.626 | 0.626 | +0.0000 |
| core_3+ind_4+ind_6+ind_5 | 6 | 0.7337 | 0.5615 | 0.570 | 0.571 | 0.567 | 0.567 | +0.0002 |
| core_3+ind_8+ind_4+ind_6+ind_5 | 7 | 0.7482 | 0.5703 | 0.520 | 0.520 | 0.541 | 0.541 | +0.0002 |

### (b) Shapley-Attribution je Erweiterung — Spearman rho und Top-5%-Overlap (C1)

Shapley = Mittel des marginalen Beitrags ueber alle 24 Reihenfolgen (exakt aus den 16 Teilmengen; Kontrollrechnung ueber Permutationen identisch). min/max = kleinster/groesster marginaler Beitrag je nach Vorgaenger-Teilmenge; Spanne = max - min.

| Erweiterung | Shapley rho | min rho (Vorgaenger) | max rho (Vorgaenger) | Spanne rho | Shapley Top-5% | min Top-5% (Vorgaenger) | max Top-5% (Vorgaenger) | Spanne Top-5% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ind_8 | +0.0093 | -0.0023 (core_3+ind_6+ind_5) | +0.0300 (core_3+ind_4+ind_5) | 0.0323 | -0.013 | -0.048 (core_3+ind_4) | +0.018 (core_3) | 0.066 |
| ind_4 | -0.1671 | -0.1984 (core_3) | -0.1352 (core_3+ind_8+ind_6+ind_5) | 0.0632 | -0.162 | -0.314 (core_3+ind_8) | -0.079 (core_3+ind_5) | 0.236 |
| ind_6 | -0.0019 | -0.0220 (core_3+ind_8) | +0.0266 (core_3+ind_4+ind_5) | 0.0486 | -0.070 | -0.160 (core_3+ind_8) | -0.026 (core_3+ind_5) | 0.134 |
| ind_5 | -0.0589 | -0.0761 (core_3) | -0.0399 (core_3+ind_8+ind_4+ind_6) | 0.0362 | -0.068 | -0.206 (core_3+ind_8) | +0.030 (core_3+ind_4+ind_6) | 0.236 |
| **Summe** | -0.2186 | | | | -0.313 | | | |
| Kern -> Voll | -0.2186 | | | | -0.313 | | | |

Sekundaer (tau, Top-1%, rank-min-Varianten):

| Erweiterung | Shapley tau [min; max] | Shapley Top-1% (C1) [min; max] | Shapley Top-1% (rank-min) [min; max] | Shapley Top-5% (rank-min) [min; max] |
|---|---:|---:|---:|---:|
| ind_8 | +0.0065 [-0.0034; +0.0208] | -0.011 [-0.056; +0.028] | -0.011 [-0.056; +0.028] | -0.013 [-0.048; +0.018] |
| ind_4 | -0.1981 [-0.2430; -0.1545] | -0.092 [-0.161; -0.006] | -0.092 [-0.163; -0.006] | -0.162 [-0.314; -0.079] |
| ind_6 | -0.0127 [-0.0416; +0.0163] | -0.025 [-0.054; +0.010] | -0.026 [-0.055; +0.010] | -0.070 [-0.160; -0.026] |
| ind_5 | -0.0907 [-0.1351; -0.0493] | -0.044 [-0.139; +0.037] | -0.044 [-0.140; +0.038] | -0.068 [-0.206; +0.030] |

### (c) Sequenzen: C1-Reihenfolge vs. umgekehrte Reihenfolge

C1-Reihenfolge: Kern -> +ind_8 -> +ind_4 -> +ind_6 -> +ind_5

| Schritt | #Ind | Spearman rho | Delta rho | Kendall tau | Delta tau | Top-5% (C1) | Delta Top-5% | Top-5% (rank-min) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| core_3 | 3 | 0.9668 | n/a | 0.8653 | n/a | 0.853 | n/a | 0.853 |
| +ind_8 | 4 | 0.9692 | +0.0024 | 0.8694 | +0.0041 | 0.871 | +0.018 | 0.871 |
| +ind_4 | 5 | 0.7887 | -0.1805 | 0.6329 | -0.2365 | 0.557 | -0.314 | 0.557 |
| +ind_6 | 6 | 0.7881 | -0.0006 | 0.6196 | -0.0133 | 0.524 | -0.033 | 0.524 |
| +ind_5 | 7 | 0.7482 | -0.0399 | 0.5703 | -0.0493 | 0.541 | +0.017 | 0.541 |

Umgekehrt: Kern -> +ind_5 -> +ind_6 -> +ind_4 -> +ind_8

| Schritt | #Ind | Spearman rho | Delta rho | Kendall tau | Delta tau | Top-5% (C1) | Delta Top-5% | Top-5% (rank-min) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| core_3 | 3 | 0.9668 | n/a | 0.8653 | n/a | 0.853 | n/a | 0.853 |
| +ind_5 | 4 | 0.8907 | -0.0761 | 0.7302 | -0.1351 | 0.675 | -0.178 | 0.675 |
| +ind_6 | 5 | 0.8857 | -0.0050 | 0.7269 | -0.0033 | 0.649 | -0.026 | 0.649 |
| +ind_4 | 6 | 0.7337 | -0.1520 | 0.5615 | -0.1654 | 0.567 | -0.082 | 0.567 |
| +ind_8 | 7 | 0.7482 | +0.0145 | 0.5703 | +0.0089 | 0.541 | -0.026 | 0.541 |

### (d) Tie-Sensitivitaet der Top-k-Overlaps (C1: nlargest keep='first' vs. rank(method='min') <= k)

| Top-k | k | max |Diff| (rank-min - C1) | Teilmenge | #Teilmengen mit Diff != 0 | max Top-Mengen-Groesse (rank-min) |
|---|---:|---:|---|---:|---:|
| 1pct | 974 | 0.0021 | core_3+ind_6 | 13 | 976 |
| 5pct | 4870 | 0.0004 | core_3+ind_8+ind_4 | 10 | 4,880 |

## Population B: nur Nicht-Platzhalter-Notices

n = 83,027 Notices (Platzhalter-Notices entfernt: 14,379); 16 Teilmengen.

### (a) Alle 16 Teilmengen (Composite = mean skipna(Kern + Teilmenge) vs. CRI-Proxy)

| Teilmenge | #Ind | Spearman rho | Kendall tau | Top-1% (C1) | Top-1% (rank-min) | Top-5% (C1) | Top-5% (rank-min) | Tie-Diff Top-5% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| core_3 | 3 | 0.9670 | 0.8665 | 0.818 | 0.818 | 0.817 | 0.817 | +0.0000 |
| core_3+ind_8 | 4 | 0.9701 | 0.8719 | 0.783 | 0.783 | 0.851 | 0.851 | +0.0000 |
| core_3+ind_4 | 4 | 0.7582 | 0.6147 | 0.627 | 0.627 | 0.545 | 0.546 | +0.0002 |
| core_3+ind_6 | 4 | 0.9473 | 0.8286 | 0.760 | 0.760 | 0.666 | 0.666 | +0.0000 |
| core_3+ind_5 | 4 | 0.8832 | 0.7245 | 0.671 | 0.671 | 0.577 | 0.577 | +0.0000 |
| core_3+ind_8+ind_4 | 5 | 0.7837 | 0.6291 | 0.676 | 0.676 | 0.510 | 0.510 | +0.0000 |
| core_3+ind_8+ind_6 | 5 | 0.9454 | 0.8251 | 0.736 | 0.736 | 0.649 | 0.649 | +0.0000 |
| core_3+ind_8+ind_5 | 5 | 0.8865 | 0.7290 | 0.616 | 0.616 | 0.577 | 0.577 | +0.0000 |
| core_3+ind_4+ind_6 | 5 | 0.7742 | 0.6119 | 0.604 | 0.604 | 0.476 | 0.476 | +0.0000 |
| core_3+ind_4+ind_5 | 5 | 0.6876 | 0.5308 | 0.570 | 0.570 | 0.528 | 0.528 | +0.0000 |
| core_3+ind_6+ind_5 | 5 | 0.8733 | 0.7106 | 0.604 | 0.604 | 0.564 | 0.564 | +0.0000 |
| core_3+ind_8+ind_4+ind_6 | 6 | 0.7854 | 0.6166 | 0.582 | 0.582 | 0.465 | 0.465 | +0.0000 |
| core_3+ind_8+ind_4+ind_5 | 6 | 0.7231 | 0.5540 | 0.523 | 0.523 | 0.514 | 0.514 | +0.0000 |
| core_3+ind_8+ind_6+ind_5 | 6 | 0.8715 | 0.7082 | 0.590 | 0.590 | 0.550 | 0.550 | +0.0000 |
| core_3+ind_4+ind_6+ind_5 | 6 | 0.7190 | 0.5479 | 0.512 | 0.512 | 0.507 | 0.507 | +0.0000 |
| core_3+ind_8+ind_4+ind_6+ind_5 | 7 | 0.7381 | 0.5599 | 0.477 | 0.477 | 0.481 | 0.481 | +0.0000 |

### (b) Shapley-Attribution je Erweiterung — Spearman rho und Top-5%-Overlap (C1)

Shapley = Mittel des marginalen Beitrags ueber alle 24 Reihenfolgen (exakt aus den 16 Teilmengen; Kontrollrechnung ueber Permutationen identisch). min/max = kleinster/groesster marginaler Beitrag je nach Vorgaenger-Teilmenge; Spanne = max - min.

| Erweiterung | Shapley rho | min rho (Vorgaenger) | max rho (Vorgaenger) | Spanne rho | Shapley Top-5% | min Top-5% (Vorgaenger) | max Top-5% (Vorgaenger) | Spanne Top-5% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ind_8 | +0.0115 | -0.0018 (core_3+ind_6) | +0.0354 (core_3+ind_4+ind_5) | 0.0372 | -0.006 | -0.036 (core_3+ind_4) | +0.034 (core_3) | 0.070 |
| ind_4 | -0.1716 | -0.2087 (core_3) | -0.1334 (core_3+ind_8+ind_6+ind_5) | 0.0753 | -0.159 | -0.341 (core_3+ind_8) | -0.049 (core_3+ind_5) | 0.292 |
| ind_6 | -0.0012 | -0.0246 (core_3+ind_8) | +0.0314 (core_3+ind_4+ind_5) | 0.0560 | -0.077 | -0.202 (core_3+ind_8) | -0.013 (core_3+ind_5) | 0.189 |
| ind_5 | -0.0676 | -0.0837 (core_3) | -0.0473 (core_3+ind_8+ind_4+ind_6) | 0.0364 | -0.094 | -0.273 (core_3+ind_8) | +0.031 (core_3+ind_4+ind_6) | 0.304 |
| **Summe** | -0.2289 | | | | -0.337 | | | |
| Kern -> Voll | -0.2289 | | | | -0.337 | | | |

Sekundaer (tau, Top-1%, rank-min-Varianten):

| Erweiterung | Shapley tau [min; max] | Shapley Top-1% (C1) [min; max] | Shapley Top-1% (rank-min) [min; max] | Shapley Top-5% (rank-min) [min; max] |
|---|---:|---:|---:|---:|
| ind_8 | +0.0077 [-0.0035; +0.0232] | -0.027 [-0.055; +0.049] | -0.027 [-0.055; +0.049] | -0.006 [-0.036; +0.034] |
| ind_4 | -0.2000 [-0.2518; -0.1483] | -0.135 [-0.192; -0.092] | -0.135 [-0.192; -0.092] | -0.159 [-0.341; -0.049] |
| ind_6 | -0.0146 [-0.0468; +0.0171] | -0.052 [-0.094; -0.023] | -0.052 [-0.094; -0.023] | -0.077 [-0.202; -0.013] |
| ind_5 | -0.0998 [-0.1429; -0.0567] | -0.127 [-0.167; -0.057] | -0.127 [-0.167; -0.057] | -0.094 [-0.273; +0.031] |

### (c) Sequenzen: C1-Reihenfolge vs. umgekehrte Reihenfolge

C1-Reihenfolge: Kern -> +ind_8 -> +ind_4 -> +ind_6 -> +ind_5

| Schritt | #Ind | Spearman rho | Delta rho | Kendall tau | Delta tau | Top-5% (C1) | Delta Top-5% | Top-5% (rank-min) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| core_3 | 3 | 0.9670 | n/a | 0.8665 | n/a | 0.817 | n/a | 0.817 |
| +ind_8 | 4 | 0.9701 | +0.0031 | 0.8719 | +0.0054 | 0.851 | +0.034 | 0.851 |
| +ind_4 | 5 | 0.7837 | -0.1864 | 0.6291 | -0.2428 | 0.510 | -0.341 | 0.510 |
| +ind_6 | 6 | 0.7854 | +0.0018 | 0.6166 | -0.0124 | 0.465 | -0.044 | 0.465 |
| +ind_5 | 7 | 0.7381 | -0.0473 | 0.5599 | -0.0567 | 0.481 | +0.015 | 0.481 |

Umgekehrt: Kern -> +ind_5 -> +ind_6 -> +ind_4 -> +ind_8

| Schritt | #Ind | Spearman rho | Delta rho | Kendall tau | Delta tau | Top-5% (C1) | Delta Top-5% | Top-5% (rank-min) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| core_3 | 3 | 0.9670 | n/a | 0.8665 | n/a | 0.817 | n/a | 0.817 |
| +ind_5 | 4 | 0.8832 | -0.0837 | 0.7245 | -0.1420 | 0.577 | -0.240 | 0.577 |
| +ind_6 | 5 | 0.8733 | -0.0099 | 0.7106 | -0.0139 | 0.564 | -0.013 | 0.564 |
| +ind_4 | 6 | 0.7190 | -0.1543 | 0.5479 | -0.1627 | 0.507 | -0.057 | 0.507 |
| +ind_8 | 7 | 0.7381 | +0.0191 | 0.5599 | +0.0120 | 0.481 | -0.026 | 0.481 |

### (d) Tie-Sensitivitaet der Top-k-Overlaps (C1: nlargest keep='first' vs. rank(method='min') <= k)

| Top-k | k | max |Diff| (rank-min - C1) | Teilmenge | #Teilmengen mit Diff != 0 | max Top-Mengen-Groesse (rank-min) |
|---|---:|---:|---|---:|---:|
| 1pct | 830 | 0.0000 | core_3 | 0 | 832 |
| 5pct | 4151 | 0.0002 | core_3+ind_4 | 1 | 4,153 |

## Interpretation

Die Shapley-Attribution der rho-Differenz Kern -> Voll (-0.219) ergibt ind_8 +0.009 [-0.002; +0.030], ind_4 -0.167 [-0.198; -0.135], ind_6 -0.002 [-0.022; +0.027], ind_5 -0.059 [-0.076; -0.040]; die groesste Interaktionsspanne zeigt ind_4 (Spanne 0.063), d. h. der marginale Beitrag dieser Erweiterung haengt in dieser Groessenordnung davon ab, welche Erweiterungen bereits im Composite sind. In umgekehrter Reihenfolge betraegt Delta rho beim ersten Schritt +ind_5 -0.076 (C1-Reihenfolge, als letzter Schritt: -0.040) und bei +ind_4 -0.152 (C1: -0.181); die Einzelschritt-Deltas sind damit Pfadgroessen der jeweiligen Reihenfolge und keine additiven Anteile der Erweiterungen an der Gesamtdivergenz. Fuer den Top-5%-Overlap ist ind_6 nicht neutral (Shapley -0.070, min/max -0.160/-0.026), waehrend sein rho-Beitrag bei -0.002 liegt; die Tie-Sensitivitaet der Top-k-Overlaps betraegt maximal 0.0004 (Top-5%) bzw. 0.0021 (Top-1%) ueber alle 16 Teilmengen.
