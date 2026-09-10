# Format-Compliance — P1-R2 (Station 7 HARDEN, R5), 2026-09-10

Soll-Werte FRISCH abgerufen (WebFetch 2026-09-10):
`https://www.cambridge.org/core/journals/data-and-policy/information/author-instructions/preparing-your-materials`
und `.../author-instructions`. Ist-Werte per `wc -w` (Whitespace-Split, portal-relevante Zaehlung, wie Abstract-Trim 2026-06-09).

| Vorgabe | Soll (Author Guidelines, woertlich) | Ist (gemessen) | hart/weich | Status | Bei FAIL: Cover Letter? |
|---|---|---|---|---|---|
| Abstract | "no more than 250 words in length" | 248 nach Loop 2 (Puffer); zwischenzeitlich 250 (Z.19, `wc -w`); vor Trim 256 (Cluster-A-Abkuerzungsexpansion +7) → zwei Straffungen ohne Inhaltsaenderung ("Contamination spans all four markets yet concentrates in Germany; the audit transfers …"; "in sampled DÖE exports") | hart | **PASS** | – |
| Policy Significance Statement | "120-word statement", "required" | 117 nach Loop 2 (ohne Label) | hart | PASS | – |
| Research-Article-Laenge | "Approx 8,000 words in length … excludes references. It is a guideline rather than a strict limit." | Body (§1–§6, ohne Referenzen/Appendices/Tabellen-Sektion/Statements) 12,823 (`wc -w`, final nach Loop 2); R1-Stand derselben Zaehlung 10,759; netto +2,064 (Plan-Budget ~700 → **ueberschritten**, s.u.) | weich | FAIL (weich) | **JA** — Response-Letter R2 Einleitung: Zuwachs auf R3-Punkte gemappt, Supplement-Angebot fuer §4.9-Detail/Table-Notes; R1-Praezedenz (10,528 akzeptiert). Entscheidung Stefan offen: Stufe 0 (so lassen) vs Appendix-E-Verschiebung (Permutationsdesign, Shapley-Detail, P2-Satz, OCP-Flag-Liste ≈ 300–400 W) |
| Pflicht-Statements | Data Availability, Funding, Competing Interests "required" | alle vorhanden (Z. "Data Availability Statement", "Funding", "Conflicts of Interest"); zusaetzlich Ethics, Author Contributions, AI-Tools, Supplementary | hart | PASS | – |
| Author Contributions | "CRediT taxonomy" (AE: Term zuerst, dann Initialen; 12 Terms wie im Portal) | "Conceptualization: S.M.; Data curation: S.M.; … Writing – review & editing: S.M." (12 Terms) | hart (AE-Pflicht) | PASS | – |
| Abkuerzungen (R1) | Erstnennung definieren (Abstract und Body) | CPV/DÖE im Abstract expandiert; neue Abkuerzungen dieses Blocks: OJS ("Official Journal Supplement (OJS)"), κ ("Cohen's κ") bei Erstnennung definiert; NaN/ρ/τ bereits R1-Bestand | hart (Reviewer) | PASS | – |
| Referenz-Stil | "Cambridge A style" | APA-nahe Liste wie R1 (unveraendert akzeptiert); OCP-2024-Eintrag korrigiert (Titel/URL live 200) | weich | PASS (Status quo R1) | – |
| Tabellen/Abbildungen | kein Cap genannt | 16 Tabellen (2 neu), 4 Figures (unveraendert); Nummerierung nach Erstnennung (§4.8 → 14, §4.9 → 15, Appendix D → 16) | – | PASS | – |
| Supplementary Material | "Material that is not essential … may be submitted as supplementary materials" | keines eingereicht; Angebot im Response-Letter | weich | PASS | – |
| Terminologie (Repo-Regel) | keine Zuschreibung Korruption/Betrug/Verdacht | Blind-Extraktion (c): keine Treffer; "Corruption Risk Index" nur als Eigenname | hart (intern) | PASS | – |

## Wordcount-Detail (Body §1–§6, `wc -w`)
- R1-HEAD 6c1aec9: 10,759 · R2-Draft final (Loop 2): 12,823 · Delta +2,064.
- Nach R3-Akzeptanz-Linse (zwei Halbsaetze, HEAD 2c95639): 12,850 · Delta +2,091 — final. Stefan-Entscheidung 2026-09-10: Stufe 0; Letter Z.15 auf 12,850 nachgezogen.
- Verteilung des Zuwachses (grob): §4.9 neu ≈ 470; §4.8 (i)–(iv) ≈ 700 (abzgl. 40 gestrichen); §4.6 ≈ +300; §5.5 ≈ +130 (nach Kuerzung des alten Absatzes); §5.3 +70; §6 +110; §3.3 +45.
- Bereits gestrafft: zweite Fassung (−195), Codex-Fixes (±0), Dedupe C020 (−25). Weitere Kuerzung ohne Verlust R3-mandatierter Inhalte nicht moeglich; Lever = Appendix E / Supplement (Stefan-Entscheidung).

## Verdict R5
- Harte Vorgaben: Abstract 250 ✔, PSS 118 ✔, Pflichtsektionen ✔, CRediT ✔, Abkuerzungen ✔ → **PASS**.
- Weiche Vorgabe Body-Laenge: FAIL (weich), durch Response-Letter-Begruendung gedeckt; Budget-Ueberschreitung gegenueber Plan §6 E3 (~700) als offene Stefan-Entscheidung markiert.
- Headline-Kanal-Pass (nachmittags, Stefan-Freigabe): +122 → 12,972 final; Letter Z.15 auf 12,970.
- Abstract-Qualifier (Massnahme 3): 248 → 250 exakt (hart PASS); 'entered'/'measured' gestrichen, Review ohne Scope-Verlust.
