# C1 — Konvergenz CRI-Proxy vs. 7-Indikator-Framework (DAP-2026-0083, R3.2c)

Datum: 2026-09-09 · Skript: `python -m scripts.analysis.run_cri_convergence`

**Grenze:** Keine Validierung. Konvergenz ist konstruktionsbedingt (geteilte Kernkomponenten). Misst nur, wie viel Divergenz aus den Erweiterungen stammt.

## Setup

- Lots (clean): 115,494; Notices nach aggregate_to_notice_level: 98,563
- Scores v1.2: 98,563 Notices, davon reliable: 97,406
- Inner Join (reliable): 97,406 Notices
- Platzhalter-Notices im Join (B1-Konvention, erstes Los, VALUE_EURO < 100 & notna): 14,379
- Sanity integrity_index == mean skipna(7 Indikatoren): max |Diff| = 0.000000
- CRI-Proxy: `compute_cri_proxy` (use_temporal=False fuer single bidder/decision period); Framework v1.2: use_temporal=True; ind_3 = max(procedure_type, no_call)

## Population A: alle reliable Notices

n = 97,406 Notices nach Join; CRI-Composite berechenbar: 97,406.

### Komponentenpaare

| Paar | CRI-Komponente | Framework-Indikator | n | Spearman rho | Anteil identisch |
|---|---|---|---:|---:|---:|
| single_bidder | cri_single_bidder | ind_1_single_bidder | 88,154 | 0.9701 | 0.001 |
| decision_period | cri_decision_period | ind_2_short_deadline | 85,355 | 0.9064 | 0.015 |
| procedure_transparency | cri_procedure_max | ind_3_procedure_transparency | 97,406 | 1.0000 | 1.000 |

### Composite-Vergleiche (CRI-Composite vs.)

| Composite | Definition | n | Spearman rho | Kendall tau | Top-1% Overlap (k) | Top-5% Overlap (k) |
|---|---|---:|---:|---:|---:|---:|
| integrity_index_7 | integrity_index aus integrity_scores.parquet (v1.2, 7 Indikatoren) | 97,406 | 0.7482 | 0.5703 | 0.520 (974) | 0.541 (4870) |
| process_composite_5 | mean skipna(ind_1, ind_2, ind_3, ind_4, ind_8) | 97,406 | 0.7887 | 0.6329 | 0.580 (974) | 0.557 (4870) |
| core_composite_3 | mean skipna(ind_1, ind_2, ind_3) — Konstruktions-Check | 97,406 | 0.9668 | 0.8653 | 0.691 (974) | 0.853 (4870) |

### Kumulative Sequenz Kern(3) -> +ind_8 -> +ind_4 -> +ind_6 -> +ind_5

| Schritt | #Ind | n | Spearman rho | Delta rho | Kendall tau | Top-5% Overlap |
|---|---:|---:|---:|---:|---:|---:|
| core_3 | 3 | 97,406 | 0.9668 | n/a | 0.8653 | 0.853 |
| +ind_8 | 4 | 97,406 | 0.9692 | 0.0024 | 0.8694 | 0.871 |
| +ind_4 | 5 | 97,406 | 0.7887 | -0.1805 | 0.6329 | 0.557 |
| +ind_6 | 6 | 97,406 | 0.7881 | -0.0006 | 0.6196 | 0.524 |
| +ind_5 | 7 | 97,406 | 0.7482 | -0.0399 | 0.5703 | 0.541 |

## Population B: nur Nicht-Platzhalter-Notices

n = 83,027 Notices nach Join (Platzhalter-Notices entfernt: 14,379); CRI-Composite berechenbar: 83,027.

### Komponentenpaare

| Paar | CRI-Komponente | Framework-Indikator | n | Spearman rho | Anteil identisch |
|---|---|---|---:|---:|---:|
| single_bidder | cri_single_bidder | ind_1_single_bidder | 73,775 | 0.9698 | 0.001 |
| decision_period | cri_decision_period | ind_2_short_deadline | 71,492 | 0.9082 | 0.015 |
| procedure_transparency | cri_procedure_max | ind_3_procedure_transparency | 83,027 | 1.0000 | 1.000 |

### Composite-Vergleiche (CRI-Composite vs.)

| Composite | Definition | n | Spearman rho | Kendall tau | Top-1% Overlap (k) | Top-5% Overlap (k) |
|---|---|---:|---:|---:|---:|---:|
| integrity_index_7 | integrity_index aus integrity_scores.parquet (v1.2, 7 Indikatoren) | 83,027 | 0.7381 | 0.5599 | 0.477 (830) | 0.481 (4151) |
| process_composite_5 | mean skipna(ind_1, ind_2, ind_3, ind_4, ind_8) | 83,027 | 0.7837 | 0.6291 | 0.676 (830) | 0.510 (4151) |
| core_composite_3 | mean skipna(ind_1, ind_2, ind_3) — Konstruktions-Check | 83,027 | 0.9670 | 0.8665 | 0.818 (830) | 0.817 (4151) |

### Kumulative Sequenz Kern(3) -> +ind_8 -> +ind_4 -> +ind_6 -> +ind_5

| Schritt | #Ind | n | Spearman rho | Delta rho | Kendall tau | Top-5% Overlap |
|---|---:|---:|---:|---:|---:|---:|
| core_3 | 3 | 83,027 | 0.9670 | n/a | 0.8665 | 0.817 |
| +ind_8 | 4 | 83,027 | 0.9701 | 0.0031 | 0.8719 | 0.851 |
| +ind_4 | 5 | 83,027 | 0.7837 | -0.1864 | 0.6291 | 0.510 |
| +ind_6 | 6 | 83,027 | 0.7854 | 0.0018 | 0.6166 | 0.465 |
| +ind_5 | 7 | 83,027 | 0.7381 | -0.0473 | 0.5599 | 0.481 |

## Interpretation

Der 3-Kern-Composite korreliert mit dem CRI-Proxy mit rho = 0.967, der 7er-Composite mit rho = 0.748; die Differenz entsteht vollstaendig entlang der Erweiterungssequenz, groesster Einzelschritt +ind_4 (Delta rho = -0.181). Diese Konvergenz ist konstruktionsbedingt (geteilte Komponenten ind_1/ind_2/ind_3 bzw. deren CRI-Gegenstuecke) und liefert KEINE Evidenz fuer Validitaet des Frameworks oder des Proxys; ob das Framework den CRI verbessert, repliziert oder verschlechtert, bleibt damit unbeantwortet. Die Messung quantifiziert lediglich, welcher Anteil der Divergenz zum CRI-Kern aus welcher Erweiterung (ind_8, ind_4, ind_6, ind_5) stammt; die Nicht-Platzhalter-Population dient als Sensitivitaetscheck, nicht als Validierung.
