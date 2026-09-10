# Final-Claim-Coverage — P1-R2-headline (jede geaenderte/neue assertive Aussage → Ledger-ID)

Quelle der Spans: `review-extract-draft-pairs.md` (13 ALT/NEU-Paare + 2 neue Tabellenzeilen), Letter-Abschnitt "Additional verification".

| # | Stelle | Span (NEU, gekuerzt) | Ledger-ID | Status | Qualifier im Text |
|---|---|---|---|---|---|
| 1 | Tab. 7 Caption | "Log contract value (quartiles) is one of the CEM matching covariates; all placeholder records fall into the lowest quartile, so the shift combines composition and re-stratification effects" | P1-HL-H3 | WITH_LIMITS | ja ("combines … not separated", §4.5) |
| 2 | §4.5 Z.174 | "Contract value (log-transformed, in quartiles) is itself one of the matching covariates, and every placeholder record falls into the lowest value quartile … composition effect … re-stratification … not separated here" | P1-HL-H3 | WITH_LIMITS | ja (scope_limit woertlich) |
| 3 | §4.3 Z.152 | "Wilson 95% CI [9.6%, 11.4%]" | P1-HL-H6 | EXACT (V5 + eigene Nachrechnung 9.58/11.41) | – |
| 4 | §4.7 Z.192 | "excluding ind_4 (six indicators, still including the value-dependent ind_5 and ind_6) … (ρ = 0.995); the four value-free indicators alone give ρ = 0.995 as well (Table 11)" | P1-HL-H7 | EXACT (six 0.99501, core4 0.99521) | Set benannt |
| 5 | §4.7 Z.196 | "ρ = 0.995 for these four value-free indicators, and 0.995 for all six indicators excluding ind_4; controls not recomputed for these diagnostic subsets" | P1-HL-H7 | EXACT | ja |
| 6 | §4.8 Z.208 | "composite of the four value-free indicators, ρ = 0.995, Table 11" | P1-HL-H7 | EXACT | Set benannt |
| 7 | §4.8 Z.214 | "Neither of the two components that disagree consumes the contract value, so neither disagreement bears on the placeholder findings, which enter through ind_5, ind_6, composite coverage, and the value-matched confounder analysis (§4.5)" | P1-HL-T2 (+H3 fuer "value-matched") | EXACT | Pfadliste = §4.5 |
| 8 | §5.5 Z.282 | "ρ = 0.995 for the four value-free indicators, §4.7" | P1-HL-H7 | EXACT | Set benannt |
| 9 | App. B G1 | "Population-level (< 2 EUR): DE 13.8% vs FR 2.2%, IT 0.9%, ES 1.6%" | P1-HL-H2 | EXACT (V1: 13.813/2.237/0.923/1.638) | Schwelle benannt |
| 10 | Tab. 11 Zeile | "Composite excluding ind_4 (six indicators, incl. ind_5 and ind_6) 0.995" | P1-HL-H7 | EXACT | – |
| 11 | Tab. 11 neu | "Composite, four value-free indicators (ind_1, ind_2, ind_3, ind_8) 0.995" | P1-HL-H7 (`h7_core_rank_stability.json` core4 0.995213) | EXACT | – |
| 12 | Tab. 11 neu | "Composite, three process indicators (ind_1, ind_2, ind_3) 0.996" | P1-HL-H7 (core3 0.995636) | EXACT | – |
| 13 | Tab. 11 Note | "retains the value-dependent ind_5 and ind_6; the value-free subsets are reported separately (same method: equal-weight mean, 73,651 common notices)" | P1-HL-H7 | EXACT (n 73,651) | – |
| 14 | Tab. 11 Note (Loop-2-Satz) | "composite of the four value-free indicators ρ = 0.995" | P1-HL-H7 | EXACT | – |
| 15 | Tab. 14 Caption | "not comparable for one (decision period, whose OpenTender value is a single constant for 72% of calculated records)" | P1-HL-T1 | EXACT (72.14 %) | – |
| L1 | Letter Intro | "re-derived every headline figure … all headline values reproduced, and three attribution or reporting imprecisions" | H1–H7 (alle EXACT/WITH_LIMITS, 0 REFUTES) | – | "three": ρ-Attribution, CEM-Kanal, zwei Reporting-Fehler als ein Punkt gezaehlt — im Abschnitt als drei Bullets |
| L2 | Letter Abschnitt Bullet 1 | "four value-free indicators ρ = 0.995, three process indicators ρ = 0.996 … attribution was not supported by an artifact before" | P1-HL-H7 | – | – |
| L3 | Letter Abschnitt Bullet 2 | "matches on quartiles of log contract value … every placeholder record … lowest value quartile … not separated" | P1-HL-H3 | – | – |
| L4 | Letter Abschnitt Bullet 3 | "France 2.3% → 2.2% (Appendix B; Table 4 and prose already correct)"; "DÖE Wilson [9.7%, 11.4%] → lower bound 9.6%" | P1-HL-H2, P1-HL-H6 | – | – |
| L5 | Letter R3.2c | "'not comparable' … single constant for 72% …; neither of the two disagreeing components consumes the contract value" | P1-HL-T1, T2 | – | – |

Ungemappte Spans: 0. Stale-Verweise: 0 (alle Ledger-Zeilen auf Stand V1–V5).
