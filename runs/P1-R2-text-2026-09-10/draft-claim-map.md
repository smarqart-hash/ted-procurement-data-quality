# Draft-Claim-Map — P1-R2 (Text-Block Cluster B + C) — Station 4 DRAFT, 2026-09-10

mode: STRICT. Draft-Stand: `paper/draft.md` nach `apply_draft.py` + `fix_draft2.py` (Auszug: `draft-changed-sections.md`).
Regel: jeder assertive Satz/Span der geaenderten Abschnitte hat eine Zeile; `neu? = JA` → VERIFY-DRAFT (IDs P1-R2-NCnn,
Wortlaut in `nc-claims-to-verify.md`). Reine Wertwiedergabe eines Ledger-Claims ist kein neuer Claim.

| draft_span (Abschnitt: Satz/Phrase) | ledger_id(s) | neu? | status-bei-DRAFT |
|---|---|---|---|
| §3.3: "Equal weighting is adopted as a convention rather than a validated choice—Fazekas and Kocsis (2020) describe the CRI as 'a simple arithmetic average of its components'" | C025 | nein (Teilzitat) | SUPPORTS_EXACT |
| §3.3: "Section 4.9 reports how sensitive the composite ranking is to it" | Querverweis | nein | – |
| §4.6 ¶2: "not an empirical discovery but an analytic consequence of the indicator's definition, since ind_5 is the standardized log contract value and 0.01 EUR ... must lie in the tail" | NC01 | JA | offen |
| §4.6 ¶2: "Price anomaly has the highest mean in the top 50 (0.959)" | Table 9 (bestehend, R1-verifiziert) | nein | bestehend |
| §4.6 ¶2: "value-free composite of the five process indicators ... leaves 5 of the 46 ... top 50, 14 ... top 100, 38 ... top 500 and top 1% (rank ≤ 936 of 93,619), median rank percentile 99.84" | C002, C003 | nein | SUPPORTS_EXACT |
| §4.6 ¶2: "only 1 of the 46 remains when ind_5 alone is removed; ... ind_6 still uses the placeholder value and lies below the record's own process mean for 41 of the 46 records, carrying the placeholder effect forward" | C004 (+ NC22 Caption) | nein / Caption JA | SUPPORTS_EXACT |
| §4.6 ¶2: "The process indicators carry these records into the upper percentile ...; the placeholder value carries them from there into the top 50—a shift within a priority list, not the creation of process anomalies" | NC02 | JA | offen |
| §4.6 ¶3: "nearly indistinguishable on single bidder (0.466 vs. 0.483) and repeat winner (0.466 vs. 0.472)" | Table 9 conditioning panel (bestehend) | nein | bestehend |
| §4.6 ¶3: Permutationstest-Design + "5 ... against 5.6 [2, 10], p = 0.97; 38 ... against 39.9 [35, 44], p = 0.56; 99.84 against 99.80 [99.73, 99.87], p = 0.37" | C006 | nein | SUPPORTS_EXACT |
| §4.6 ¶3: "fully accounted for by conditioning ... property of the selection mechanism, not of the placeholder records ... neither confirmed nor refuted" | NC03 | JA | offen |
| §4.6 ¶3: "without the value channel, 5 rather than 46 ... one inflated value-dependent indicator suffices for that shift" | C002 + NC04 | JA (Mechanismus) | offen |
| Table 9 Caption + Leave-one-out (1/46; 5/46, 14, 38, 38, 99.84; "ind_6 still uses the placeholder value in scoring v1.1") | C002, C003, C004, NC22 | Caption JA | offen |
| §4.8 (bestehend, gekuerzt): "The proxy is a methodologically faithful approximation ..., not a replication of OpenTender's production index; the published OpenTender indicators themselves are compared with the framework below." | bestehend + Ueberleitung | nein | – |
| §4.8 (i): "CRI proxy ... ρ = 0.967 on 97,406 reliable notices, ... 0.789, ... 0.748" | C014 (+ NC24 Konsistenz) | nein | SUPPORTS_EXACT, qualifier "by construction" im Satz |
| §4.8 (i): "This convergence is by construction ... not validity evidence; its use is diagnostic" | C014 qualifier_required | nein | erfuellt |
| §4.8 (i): "gap ... (Δρ = −0.219) arises entirely from the four extensions" | C016 + NC05 | JA (Label) | offen |
| §4.8 (i): "largest driver (−0.167) ... second-largest (−0.059); ... negligible ... ind_6 does reduce top-5% overlap (−0.070), so its effect is confined to the tail" | C016 + NC06 | JA (Labels) | offen |
| §4.8 (i): "attribution convention, not additive shares" | C016 qualifier_required | nein | erfuellt |
| §4.8 (i): "pattern is unchanged on non-placeholder notices" | C018 | nein (Paraphrase) | SUPPORTS_EXACT |
| §4.8 (ii): OpenTender-Export, 0–100-Skala, "verified empirically on four criteria", "multiple valid bids is never calculated in the German export (status INSUFFICIENT_DATA or absent)" | C019 (scope_limit woertlich) + NC25 | nein | SUPPORTS_WITH_LIMITS, scope_limit im Text |
| §4.8 (ii): "links 96,814 of the 98,563 framework notices (98.2%; 90.3% in 2018 to 99.9% in 2022–2023; the unmatched remainder is discussed in §5.5)" | C020 | nein | SUPPORTS_WITH_LIMITS (scope_limit-Text steht in §5.5) |
| §4.8 (ii): "convergent validity against the published system computed on the same TED source, not ground truth" | C023 qualifier_required | nein | erfuellt |
| §4.8 (ii): "replicates ... (κ = 0.909) and ... (κ = 0.933) ..., partly replicates ... (κ = 0.440; OpenTender flags 3,395 ...), does not replicate ... (ρ = −0.03), ... single middle value for 72% ... date basis not exposed" | C022 + NC07 | JA (Labels) | offen |
| §4.8 (ii): "At index level ... not comparable (ρ = 0.25–0.34; top-5% overlap 0.42–0.52), as expected when each contains components the other lacks and one shared component does not agree" | C023 + NC08 | JA (Mechanismus, qualifiziert "as expected") | offen |
| §4.8 (ii): "whether the framework improves or degrades ... cannot be settled by this benchmark and remains open (§5.5)" | Plan-Grenze (Codex-Befund b) | nein (Scope-Aussage) | – |
| §4.8 (iii): "It does not [ingest]." / "does not carry 0.01 EUR forward as an amount; it loses it as a missing value" | C024 + NC09 | JA (Interpretation) | offen |
| §4.8 (iii): "final price is empty in 97.8% ..., never equals the TED value, never below 100 EUR; among notices with a calculated TRANSPARENCY_VALUE_MISSING status (13,862 placeholder / 68,382 regular), ... 96.5% ... against 1.4% ..., 89.8%" | C024 (scope_limit Nenner woertlich) | nein | SUPPORTS_WITH_LIMITS, scope_limit im Text |
| §4.8 (iii): "consistent with the missing-value characterisation in prior TED data-quality work (§2)" | C027 → nur Querverweis | nein | NOT_ENOUGH_INFO → kein neuer Lit-Claim, Querverweis-Regel erfuellt |
| §4.8 (iii): "its only trace is a flag that reads as a data-quality signal, not an integrity signal" | C021 + NC10 | JA (Label) | offen |
| §4.8 (iv): "not offered as an improvement on the CRI; it is the vehicle for the audit, and the audit ... is the contribution" | Framing (Plan §1, Stefan-Entscheidung) | nein (Positionierung) | – |
| §4.8 (iv): "two drivers ... repeat winner (name quality, fragile §4.7) and price anomaly (value field) — data-quality findings, not construct-validity findings; contract splitting adds the cascade artifact of Table 8" | C016 + §4.7/Table 8 bestehend + NC11 | JA (Label) | offen |
| §4.8 (iv): "A user who extends a process-based CRI with value-dependent flags inherits the exposure this paper documents (§4.9)" | NC12 | JA (Mechanismus) | offen |
| §4.9 ¶1: Varianten (a)–(d) Definition | b12 Spezifikation (C010 Kontext) | nein (Definition) | – |
| §4.9 ¶1: "v1.2 sets ind_5 to NaN and ind_6 to 0 for all 14,379 placeholder notices" | C008 | nein | SUPPORTS_EXACT |
| §4.9 ¶1: "complete-case population ... (63,268 notices, 64.2%), ... no placeholder notices by construction and also excludes the 10,533 notices with null contract value" | C009 | nein | SUPPORTS_EXACT |
| §4.9 ¶1: "removing ind_5 changes the ranking appreciably (ρ = 0.901; 63%), value-free more so (0.883; 57%), two-tier differs most in the extreme tail (top-50 overlap 0.34) despite the highest overall correlation (0.922)" | C010 + NC13 | JA (Labels) | offen |
| §4.9 ¶1: "not redundant ... low (ρ = 0.028) ... strictly highest single indicator for 6.5% ... (5.4%) ... acts through the average rather than as the single maximum" | C012, C013 + NC14 | JA (Interpretation) | offen |
| §4.9 ¶1: "correlations lie in the same range (ρ = 0.938, 0.924, 0.896, two-tier lowest rather than highest), but weighting and missingness change together there" | C011 + NC15 | JA | offen |
| §4.9 ¶2: "ind_5 carries a rank-relevant signal with low rank correlation to the process indicators, and the validity of that signal depends entirely on the quality of the value field: on genuine values a price-outlier measure, on a placeholder a deterministic artifact" | C012 + NC16 | JA (Definition/Inferenz) | offen |
| §4.9 ¶2: "the variants show how much the ranking depends on the specification, not which specification is right; no external criterion validates any weighting here" | NC17 | JA | offen |
| §4.9 ¶2: "Retaining ind_5 reproduces the audited specification; it does not endorse its inclusion or equal weighting in operational risk screening." + Empfehlung getrennte Dimension, Gewichtung offen | Position (Plan §6 Entscheidung 1, Stefan) | nein (normativ) | – |
| §4.9 ¶2: "among the integrity indicators calculated in the German OpenTender export, none uses the contract value as an input (it enters only the transparency indicator TRANSPARENCY_VALUE_MISSING, a presence check)" | C021 (scope_limit woertlich) | nein | SUPPORTS_WITH_LIMITS, scope_limit im Text |
| §4.9 ¶2: "practitioner guidance lists value-based flags such as tender value above/below category average, unreasonably low or high line items, and award-versus-final-amount differences (Open Contracting Partnership, 2024, R016/R017/R031/R059) alongside process-based flags" | C026 (scope_limit woertlich) | nein | SUPPORTS_WITH_LIMITS, scope_limit im Text |
| §5.3 Bullet: Transformation eines Rohfelds erbt Feldqualitaet; Prozessindikatoren aus codierten Feldern ohne diese Kopplung | NC18 | JA (Definition/Inferenz) | offen |
| §5.5 "No direct test": "For OpenTender.eu this is now tested and does not hold: ... loses placeholder values as missing" | C024 + NC09 | JA (cross-section) | offen |
| §5.5: "2,917 award references in 2023 use an identifier format outside the OJS pattern and cannot be keyed to the TED CSV" | C020 (scope_limit woertlich) | nein | SUPPORTS_WITH_LIMITS, scope_limit im Text |
| §5.5: "component-level agreement in Table 14 is convergent validity against the published system computed on the same TED source, not ground truth" | C023 qualifier | nein | erfuellt |
| §5.5: "ρ = 0.995, §4.7" / "instability ... confined to the frequency-based repeat-winner extension" | bestehend (R1) | nein | bestehend |
| §5.5 "Composite weighting": keine externe Validierung; Varianten zeigen Rang-Sensitivitaet, nicht Richtigkeit; improves/replicates/degrades offen | NC17 (cross-section) + Plan-Grenze | nein (Limitation) | – |
| §6: "does not ingest German placeholders as amounts but loses them as missing values, so the exposure falls on analyses that use the TED value fields directly ...; the effect on other systems, such as the ... Single Market Scoreboard, was not tested" | C024 + NC09 + NC19 | JA (Scope) | offen |
| §6: "The framework is the vehicle for that audit, not its contribution: where it departs from the CRI core, it does so through indicators whose validity depends on field quality" | Framing + NC11 (cross-section) | nein (Positionierung) | – |
| §6: "calls on the maintainers ... to document how German placeholder values are handled—the benchmark indicates they are dropped as missing—so that users do not read the resulting value-missing rate as a transparency signal" | C024 + NC09/NC10 (cross-section) | nein | – |
| Table 14 Caption + Panel A/B/C + Notes | C019, C020, C022, C023, C024 + NC20 (Zellen E2E) | Zellen JA (E2E) | offen → viz-coverage |
| Table 15 Caption + Zellen + Notes | C008–C013 + NC21 (Zellen E2E) | Zellen JA (E2E) | offen → viz-coverage |
| Data Availability: OpenTender-Quelle, Lizenz CC BY-NC-SA 4.0, URL, Checksums | NC23 | JA (spec/literatur) | offen |
| Referenz OCP 2024: Titel + URL | C026 Nebenbefund; Live-Check 2026-09-10 (HTTP 200, PDF-Titelseite "Red flags in public procurement — A guide to using data to detect and mitigate risks", OCP 2024) | nein (selbst gegengeprueft) | SUPPORTS_EXACT |

## Zaehlung
- Ledger-Claims (C001–C027) im Draft verwendet: C002, C003, C004, C006, C008, C009, C010, C011, C012, C013, C014, C016, C018, C019, C020, C021, C022, C023, C024, C025, C026, (C027 nur Querverweis). Nicht verwendet: C001 (steht bereits als 46/50 in §4.6 ¶1), C005 (Indikatormittel — Table 9 traegt sie), C007 (Null-Top-50-Platzhalterzahl 45,45 — bewusst weggelassen, Wortbudget), C015 (Komponentenpaare — weggelassen, Wortbudget), C017 (Marginal-Reihenfolge — weggelassen, Qualifier "attribution convention" bleibt).
- Neue Claims → VERIFY-DRAFT: NC01–NC25 (`nc-claims-to-verify.md`).
- Scope-Limits WITH_LIMITS woertlich im Text: C019 (§4.8 ii), C020 (§5.5), C021 (§4.9), C024 (§4.8 iii), C026 (§4.9). Qualifier: C014 "by construction" (§4.8 i), C016 "attribution convention, not additive shares" (§4.8 i), C023 "not ground truth" (§4.8 ii, Table 14 Caption, §5.5).
