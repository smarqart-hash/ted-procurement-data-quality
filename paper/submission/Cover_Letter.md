# Cover Letter

Stefan Marquart
Independent Researcher
Munich, Germany
stefan.marquart@gmx.de

---

Dear Editors of Data & Policy,

I am submitting the manuscript entitled **"Silent Placeholder Contamination in EU Procurement Data: A Field-Level Audit of TED Contract Values"** for consideration as a Research Article in Data & Policy.

## Why Data & Policy

This manuscript addresses a data quality failure at the intersection of data science and public policy — precisely the nexus that Data & Policy serves. The Tenders Electronic Daily (TED) database underpins procurement transparency across the EU and informs policy tools used by the European Court of Auditors, anti-corruption organizations, and the European Commission's Single Market Scoreboard. This study demonstrates that 13.8% of German construction contract values are placeholder artifacts that silently propagate through analytical pipelines, compromising integrity indicators and downstream policy analyses.

## Summary of Contribution

The paper makes three contributions:

1. **A transferable three-stage audit method** (spike detection, cross-country benchmarking, upstream triangulation) for detecting silent data contamination in administrative databases — applicable beyond TED to any government data system where placeholder values mimic genuine entries.

2. **A population-level empirical diagnosis** documenting that Germany's placeholder rate is 6–15× higher than France, Italy, or Spain, that the problem persists in the newer eForms standard, and that it affects all 42 CPV sectors.

3. **A cascade analysis** demonstrating how a single corrupted field silently compromises a seven-indicator integrity scoring framework — shifting confounder effect sizes by 42% and generating false analytical leads.

## Policy Relevance

The findings have direct implications for EU data governance: improved input validation in e-procurement software — as demonstrated by Italy's rate of 0.9% — could substantially reduce the problem. The eForms standard already provides the technical mechanism (BT-195 unpublished fields); what is needed is consistent implementation. The manuscript provides concrete recommendations for software vendors, EU regulators, and TED/DÖE platform operators.

## Methodological Rigor

The analysis is supported by 573 automated tests, version-controlled validation gates defined before data contact, systematic adversarial self-review, and manual validation of entity resolution (86% precision, n = 100). All analysis code is publicly available (MIT License, archived on Zenodo) and remains so after publication.

## Disclosure

This research received no external funding. The author used Claude Code (Anthropic) as an AI-assisted programming tool during data processing and statistical analysis; all research design, interpretation, and conclusions are solely the author's responsibility.

I confirm that this manuscript has not been published elsewhere and is not under consideration by another journal.

Thank you for considering this submission.

Sincerely,
Stefan Marquart
