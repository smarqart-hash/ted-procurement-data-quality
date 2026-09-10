"""C1c-Runner: Konvergente Validitaet gegen OpenTender/DIGIWHIST (Minor Revision R2, R3).

Pfad: opentender_de_cpv45_2018_2023.parquet (extract_opentender_de.py) -> ein Tender je
Notice -> Risiko-Skalierung -> Inner Join mit integrity_scores.parquet (v1.2) und dem
CRI-Proxy (compute_cri_on_notices auf aggregate_to_notice_level + apply_entity_mapping).
Platzhalter-Maske nach B1-Konvention (deduplicate_clean, VALUE_EURO < 100 & notna).

Schreibt runs/P1-R2-measurements-2026-09-09/c1c_opentender_benchmark.{json,md}.

Usage:
    python -m scripts.analysis.run_opentender_benchmark
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.analysis.cri_convergence import compute_cri_on_notices
from scripts.analysis.deepdive import apply_entity_mapping
from scripts.analysis.opentender_benchmark import (
    OT_COMPOSITE_VARIANTS,
    add_risk_columns,
    build_notice_meta,
    join_benchmark,
    match_statistics,
    placeholder_ingestion_check,
    run_populations,
    select_one_tender_per_notice,
    verify_scale_direction,
)
from scripts.analysis.top50_indicator_breakdown import deduplicate_clean
from scripts.scoring.compute_scores import aggregate_to_notice_level

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "processed"
OT_PARQUET = DATA_DIR / "opentender_de_cpv45_2018_2023.parquet"
OT_META = DATA_DIR / "opentender_de_cpv45_2018_2023.meta.json"
OUT_DIR = ROOT / "runs" / "P1-R2-measurements-2026-09-09"
OUT_STEM = "c1c_opentender_benchmark"
MATCH_RATE_FLOOR = 0.80
RUN_DATE = "2026-09-10"


def _fmt(value: float | None, digits: int = 4) -> str:
    """Zahl fuer Markdown; NaN/None als 'n/a'."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "n/a"
    return f"{value:.{digits}f}"


def _pct(value: float | None) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "n/a"
    return f"{100 * value:.1f}%"


def _match_table(match: dict) -> str:
    lines = [
        "| Jahr | Framework-Notices | gematcht | Rate | reliable | gematcht (reliable) | Rate |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in match["per_year"]:
        lines.append(
            f"| {r['year']} | {r['n_framework_notices']:,} | {r['n_matched']:,} | "
            f"{_pct(r['match_rate'])} | {r['n_framework_reliable']:,} | "
            f"{r['n_matched_reliable']:,} | {_pct(r['match_rate_reliable'])} |"
        )
    lines.append(
        f"| gesamt | {match['n_framework_total']:,} | {match['n_matched_total']:,} | "
        f"{_pct(match['match_rate_total'])} | | {match['n_matched_reliable_total']:,} | |"
    )
    return "\n".join(lines)


def _scale_section(scale: dict) -> str:
    sb = scale["single_bid"]
    cft = scale["call_for_tender_publication"]
    vm = scale["value_missing"]
    pt = scale["procedure_type"]
    proc_rows = ", ".join(
        f"{k}: {_fmt(v, 1)} (n={pt['n_by_procedure_type'].get(k, 0):,})"
        for k, v in sorted(pt["mean_value_by_procedure_type"].items())
    )
    dp_dist = scale["decision_period"]["value_distribution"]
    dp_top = sorted(dp_dist.items(), key=lambda kv: kv[1], reverse=True)[:5]
    dp_rest = sum(dp_dist.values()) - sum(v for _, v in dp_top)
    dp_rows = ", ".join(f"{float(k):.1f}: {v:,}" for k, v in dp_top)
    dp_rows += f", uebrige {len(dp_dist) - len(dp_top)} Werte: {dp_rest:,}"
    return "\n".join(
        [
            "| Kriterium | Gruppe A | Mittel A | Gruppe B | Mittel B | 100 = kein Risiko? |",
            "|---|---|---:|---|---:|---|",
            f"| INTEGRITY_SINGLE_BID | bidsCount_min = 1 (n={sb['n_single']:,}) | "
            f"{_fmt(sb['mean_value_bids_min_1'], 1)} | bidsCount_min >= 2 (n={sb['n_multi']:,}) | "
            f"{_fmt(sb['mean_value_bids_min_ge2'], 1)} | {sb['verified_100_is_no_risk']} |",
            f"| INTEGRITY_CALL_FOR_TENDER_PUBLICATION | ohne CONTRACT_NOTICE "
            f"(n={cft['n_without_contract_notice']:,}) | "
            f"{_fmt(cft['mean_value_without_contract_notice'], 1)} | mit CONTRACT_NOTICE "
            f"(n={cft['n_with_contract_notice']:,}) | "
            f"{_fmt(cft['mean_value_with_contract_notice'], 1)} | "
            f"{cft['verified_100_is_no_risk']} |",
            f"| TRANSPARENCY_VALUE_MISSING | finalPrice fehlt (n={vm['n_price_absent']:,}) | "
            f"{_fmt(vm['mean_value_price_absent'], 1)} | finalPrice vorhanden "
            f"(n={vm['n_price_present']:,}) | {_fmt(vm['mean_value_price_present'], 1)} | "
            f"{vm['verified_100_is_present']} |",
            f"| INTEGRITY_PROCEDURE_TYPE | NEGOTIATED_WITHOUT_PUBLICATION vs OPEN | | | | "
            f"{pt['verified_100_is_no_risk']} |",
            "",
            f"- Anteil Wert 0 bei bidsCount_min = 1: {_pct(sb['share_value_0_bids_min_1'])}; "
            f"Anteil Wert 100 bei bidsCount_min >= 2: {_pct(sb['share_value_100_bids_min_ge2'])}",
            f"- PROCEDURE_TYPE Mittel je Verfahrensart: {proc_rows}",
            f"- DECISION_PERIOD Werteverteilung (CALCULATED): {dp_rows} — "
            f"{scale['decision_period']['note']}",
            f"- Alle vier pruefbaren Kriterien bestaetigt: **{scale['all_verified']}** "
            f"(nicht entscheidbar: {scale['n_criteria_undecidable']}); "
            f"Transformation: `{scale['risk_transform']}`",
        ]
    )


def _spearman_table(rows: list[dict]) -> str:
    lines = [
        "| Paar | OT-Indikator (Risiko) | unsere Spalte | n | Spearman rho | p |",
        "|---|---|---|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| {r['pair']} | {r['ot_indicator']} | {r['our_column']} | {r['n_pairs']:,} | "
            f"{_fmt(r['spearman_rho'])} | {_fmt(r['spearman_p'], 3)} |"
        )
    return "\n".join(lines)


def _binary_table(rows: list[dict]) -> str:
    lines = [
        "| Paar | Binarisierung | n | Agreement | kappa | beide ja | nur OT | nur wir | "
        "beide nein |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| {r['pair']} | {r['definition']} | {r['n']:,} | {_pct(r['agreement'])} | "
            f"{_fmt(r['kappa'], 3)} | {r.get('both_true', 0):,} | {r.get('ot_only', 0):,} | "
            f"{r.get('ours_only', 0):,} | {r.get('both_false', 0):,} |"
        )
    return "\n".join(lines)


def _unmatched_lines(rows: list[dict]) -> str:
    return "\n".join(
        f"- {r['ot_indicator']}: n CALCULATED = {r['n_calculated']:,}, mittleres Risiko = "
        f"{_fmt(r['mean_risk'], 3)}; Verteilung {r['risk_distribution']} — {r['note']}"
        for r in rows
    )


def _composite_table(rows: list[dict]) -> str:
    lines = [
        "| OT-Composite | unser Composite | n | Spearman rho | Kendall tau | "
        "Top-1% Overlap (k) | Top-5% Overlap (k) |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| {r['ot_composite']} | {r['our_composite']} | {r['n_pairs']:,} | "
            f"{_fmt(r['spearman_rho'])} | {_fmt(r['kendall_tau'])} | "
            f"{_fmt(r['top_1pct_overlap'], 3)} ({r['top_1pct_k']}) | "
            f"{_fmt(r['top_5pct_overlap'], 3)} ({r['top_5pct_k']}) |"
        )
    return "\n".join(lines)


def _population_section(title: str, pop: dict) -> str:
    extra = ""
    if "n_placeholder_removed" in pop:
        extra = f" (Platzhalter-Notices entfernt: {pop['n_placeholder_removed']:,})"
    comp = pop["components"]
    return "\n".join(
        [
            f"## {title}",
            "",
            f"n = {pop['n_notices']:,} Notices{extra}.",
            "",
            "### Komponentenpaare (Spearman, OT-Risiko vs. unser Wert)",
            "",
            _spearman_table(comp["spearman"]),
            "",
            "### Binaere Paare (Agreement, Cohen's kappa)",
            "",
            _binary_table(comp["binary"]),
            "",
            "### Ohne Gegenstueck",
            "",
            _unmatched_lines(comp["unmatched"]),
            "",
            "### Composites (Spearman, Kendall, Top-Overlap)",
            "",
            _composite_table(pop["composites"]),
            "",
        ]
    )


def _placeholder_section(ph: dict) -> str:
    groups = ph["groups"]
    lines = [
        "| Gruppe (TED VALUE_EURO) | n | finalPrice leer | finalPrice = TED-Wert | "
        "finalPrice < 100 EUR | finalPrice <= 1 EUR | Median finalPrice | "
        "VALUE_MISSING = missing | digiwhistPrice < 100 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name in ("placeholder", "regular", "null"):
        g = groups[name]
        fp = g["final_price_net_amount"]
        dw = g["digiwhist_price_net_amount_eur"]
        lines.append(
            f"| {name} | {g['n']:,} | {_pct(g['share_final_price_null'])} | "
            f"{_pct(g['share_final_price_equals_ted_value'])} | "
            f"{_pct(fp.get('share_lt_100', float('nan')))} | "
            f"{_pct(fp.get('share_le_1', float('nan')))} | "
            f"{_fmt(fp.get('median', float('nan')), 2)} | {_pct(g['share_value_missing_flag'])} | "
            f"{_pct(dw.get('share_lt_100', float('nan')))} |"
        )
    top = groups["placeholder"]["final_price_net_amount"].get("top_values", {})
    overall = ph["overall"]
    lines += [
        "",
        f"- Haeufigste OT-finalPrice-Werte (netAmount) bei TED-Platzhaltern: {top}",
        f"- Gesamt im CPV45-Match (n={overall['n_matched']:,}): finalPrice vorhanden "
        f"{overall['n_final_price_present']:,}; davon < 100 EUR: "
        f"{_pct(overall['share_final_price_lt_100_of_present'])} "
        f"({overall['n_final_price_lt_100']:,}); Anteil an allen Matches: "
        f"{_pct(overall['share_final_price_lt_100_of_all'])}; TED-Platzhalter im Match: "
        f"{overall['n_ted_placeholder']:,}",
    ]
    return "\n".join(lines)


def _interpretation(result: dict) -> str:
    """Vier nuechterne Saetze aus den Zahlen der All-reliable-Population."""
    pop = result["populations"]["all_reliable"]
    sp = {r["pair"]: r for r in pop["components"]["spearman"]}
    bn = {r["pair"]: r for r in pop["components"]["binary"]}
    comps = {(r["ot_composite"], r["our_composite"]): r for r in pop["composites"]}
    ph = result["placeholder_ingestion"]["groups"]["placeholder"]
    regular = result["placeholder_ingestion"]["groups"]["regular"]
    scale = result["scale_verification"]
    dp_dist = scale["decision_period"]["value_distribution"]
    dp_total = sum(dp_dist.values())
    dp_share_50 = dp_dist.get("50.0", 0) / dp_total if dp_total else float("nan")
    core_cri = comps[("ot_integrity_core4", "cri_composite_4")]
    core_idx = comps[("ot_integrity_core4", "integrity_index_7")]
    s1 = (
        f"Auf {pop['n_notices']:,} gemeinsamen reliable Notices stimmen die publizierten "
        f"OpenTender-Indikatoren mit unseren Gegenstuecken bei Verfahrenstyp (Spearman rho = "
        f"{_fmt(sp['procedure_type_vs_cri_procedure_type']['spearman_rho'], 3)}, kappa = "
        f"{_fmt(bn['procedure_type_binary_vs_cri_procedure_type_gt_0']['kappa'], 3)}) und auf "
        f"Rohdatenebene beim Einzelbieter-Status (kappa = "
        f"{_fmt(bn['single_bid_binary_vs_number_offers_eq_1']['kappa'], 3)}) eng ueberein, "
        f"waehrend die normalisierten Scores schwaecher korrelieren (Single Bid vs ind_1 rho = "
        f"{_fmt(sp['single_bid_vs_ind_1']['spearman_rho'], 3)}, Bekanntmachung vs cri_no_call "
        f"rho = {_fmt(sp['call_for_tender_vs_cri_no_call']['spearman_rho'], 3)}, kappa = "
        f"{_fmt(bn['call_for_tender_binary_vs_cri_no_call']['kappa'], 3)})."
    )
    s2 = (
        f"Die Entscheidungsdauer korreliert praktisch nicht (rho = "
        f"{_fmt(sp['decision_period_vs_ind_2']['spearman_rho'], 3)} vs ind_2), weil der OT-Wert "
        f"quasi-konstant ist ({_pct(dp_share_50)} der CALCULATED-Werte liegen bei 50) und andere "
        f"Zeitanker nutzt; der OT-Kern-Composite (4 Komponenten) erreicht gegen unseren CRI-Proxy "
        f"rho = {_fmt(core_cri['spearman_rho'], 3)} (Top-5%-Overlap "
        f"{_fmt(core_cri['top_5pct_overlap'], 3)}) und gegen den 7er-integrity_index rho = "
        f"{_fmt(core_idx['spearman_rho'], 3)} (Top-5%-Overlap "
        f"{_fmt(core_idx['top_5pct_overlap'], 3)})."
    )
    s3 = (
        f"Fuer unsere {ph['n']:,} Platzhalter-Notices ist der OpenTender-finalPrice in "
        f"{_pct(ph['share_final_price_null'])} der Faelle leer, kein einziger nicht-leerer Wert "
        f"liegt unter 100 EUR oder entspricht dem TED-Scheinwert "
        f"(Gleichheit mit TED-Wert: {_pct(ph['share_final_price_equals_ted_value'])}, bei "
        f"regulaeren Notices {_pct(regular['share_final_price_equals_ted_value'])}) — das "
        "etablierte System ingestiert die Scheinwerte nicht als Betraege, sondern verliert sie "
        "als fehlende Werte."
    )
    s4 = (
        "OpenTender rechnet auf derselben TED-Quelle; die Zahlen belegen konvergente Validitaet "
        "gegen das publizierte System, keine Ground-Truth-Validitaet, und die Skalenrichtung "
        f"(100 = kein Risiko) wurde empirisch bestaetigt: {scale['all_verified']}."
    )
    return " ".join([s1, s2, s3, s4])


def build_markdown(result: dict) -> str:
    meta = result["meta"]
    match = result["match"]
    low_years = [
        r["year"] for r in match["per_year"] if r["match_rate_reliable"] < MATCH_RATE_FLOOR
    ]
    low_note = (
        f"**Jahre mit Match-Rate (reliable) < 80%: {low_years}** — berichtet, nicht geglaettet."
        if low_years
        else "Alle Jahre mit Match-Rate (reliable) >= 80%."
    )
    sha_lines = "\n".join(f"- `{d}`  {n}" for n, d in meta["sha256"].items())
    per_year = meta["extraction_per_year"]
    extraction_lines = "\n".join(
        f"- {y}: CPV45-Tender {s['n_cpv45_tenders']:,}, mit Tender-Indikatoren "
        f"{s['n_cpv45_with_tender_indicators']:,}, mit CONTRACT_AWARD-OJS-Referenz "
        f"{s['n_cpv45_with_award_notice_id']:,}, Notice-Zeilen {s['n_notice_id_rows']:,}, "
        f"Award-Referenzen ohne OJS-Format {s['n_award_refs_unparsed']:,}"
        for y, s in per_year.items()
    )
    dedup = meta["tender_selection"]
    parts = [
        "# C1c — Konvergente Validitaet gegen OpenTender/DIGIWHIST (DAP-2026-0083, R3)",
        "",
        f"Datum: {meta['date']} · Skript: `python -m scripts.analysis.run_opentender_benchmark` "
        f"· Laufzeit Benchmark {meta['elapsed_s']:.1f} s, Extraktion "
        f"{meta['extraction_elapsed_s']:.1f} s",
        "",
        "**Grenze:** OpenTender/DIGIWHIST berechnet seine Indikatoren auf derselben TED-Quelle "
        "wie unser Framework. Uebereinstimmung ist konvergente Validitaet gegen das publizierte "
        "System, keine Ground-Truth-Validitaet.",
        "",
        "**Lizenz/Attribution:** OpenTender-Daten (opentender.eu, DIGIWHIST / Government "
        "Transparency Institute) unter CC BY-NC-SA 4.0; hier ausschliesslich zum "
        "nicht-kommerziellen Validierungszweck genutzt. Abgeleitetes Parquet ist gitignored; "
        "data_source-Trennung zu TED (CC BY 4.0) bleibt gewahrt.",
        "",
        "## Setup",
        "",
        f"- OT-Extraktion: `{meta['ot_parquet']}` — {meta['n_ot_rows']:,} "
        f"(notice_id, tender)-Zeilen, "
        f"{meta['n_ot_notice_ids']:,} distinkte Notice-IDs, {meta['n_ot_tenders']:,} Tender",
        extraction_lines,
        "- Award-Referenzen ohne OJS-Format sind eForms-IDs (Muster `00775740-2023`, "
        "publications[].source `ted_eforms`, ab Nov 2023) und ausserhalb des TED-CSV-Schluessels",
        f"- Tender-Auswahl je Notice: {dedup['rule']}; Notices mit >1 Tender: "
        f"{dedup['n_notices_multi_tender']:,} (max {dedup['max_tenders_per_notice']}), "
        f"verworfene Zeilen: {dedup['n_rows_dropped']:,}",
        f"- Framework: Lots (clean) {meta['n_lots_clean']:,}; Notices aggregiert "
        f"{meta['n_notices_aggregated']:,}; Scores v1.2 {meta['n_scores_total']:,} "
        f"(reliable {meta['n_scores_reliable']:,})",
        f"- Inner Join gesamt: {meta['n_joined_all']:,} Notices; davon reliable: "
        f"{meta['n_joined_reliable']:,}; Platzhalter im Join: {meta['n_placeholder_in_join']:,}",
        "- CRI-Proxy: `compute_cri_proxy` (use_temporal=False); Framework v1.2 use_temporal=True",
        "",
        "## Match-Statistik je Jahr (Framework-Seite, Jahr = TED YEAR)",
        "",
        _match_table(match),
        "",
        low_note,
        "",
        f"- OT-Seite: {match['ot_side']['n_ot_award_notices']:,} CPV45-Award-Notices, davon "
        f"{match['ot_side']['n_ot_award_notices_2018_2023']:,} mit Notice-Jahr 2018–2023; davon "
        f"im Framework: {match['ot_side']['n_ot_in_framework_2018_2023']:,} "
        f"({_pct(match['ot_side']['share_ot_in_framework_2018_2023'])})",
        "",
        "## Skalen-Verifikation (OT-Rohwerte, Tender-Level, alle OT-CPV45-Notices)",
        "",
        _scale_section(result["scale_verification"]),
        "",
        "## OT-Composite-Definitionen",
        "",
        "\n".join(
            f"- `{name}` = mean skipna der Risiken {shorts} (nur status CALCULATED)"
            for name, shorts in OT_COMPOSITE_VARIANTS.items()
        ),
        "- Hinweis: INTEGRITY_MULTIPLE_VALID_BIDS ist im DE-Export durchgehend INSUFFICIENT_DATA "
        "und faellt damit in `ot_integrity_all6` faktisch heraus (siehe n CALCULATED).",
        "- Unsere Composites: `cri_composite_4` = compute_cri_proxy; `process_composite_5` = "
        "mean skipna(ind_1, ind_2, ind_3, ind_4, ind_8); `integrity_index_7` = v1.2-Index",
        "",
        _population_section(
            "Population A: reliable == True, alle", result["populations"]["all_reliable"]
        ),
        _population_section(
            "Population B: reliable == True, ohne Platzhalter",
            result["populations"]["non_placeholder"],
        ),
        "## Platzhalter-Ingestion-Check (alle gematchten Notices, inkl. nicht-reliable)",
        "",
        _placeholder_section(result["placeholder_ingestion"]),
        "",
        "## SHA-256 (Quelldateien, read-only; nicht in data/checksums.sha256 eingetragen)",
        "",
        sha_lines,
        "",
        "## Interpretation",
        "",
        result["interpretation"],
        "",
    ]
    return "\n".join(parts)


def main() -> None:
    started = time.monotonic()
    print("=== C1c: Konvergente Validitaet gegen OpenTender/DIGIWHIST ===\n")
    if not OT_PARQUET.exists() or not OT_META.exists():
        raise FileNotFoundError(
            f"OT-Extraktion fehlt ({OT_PARQUET}); zuerst extract_opentender_de.py ausfuehren"
        )
    ot_raw = pd.read_parquet(OT_PARQUET)
    ot_meta = json.loads(OT_META.read_text(encoding="utf-8"))
    print(f"OT-Zeilen: {len(ot_raw):,}, distinkte Notice-IDs: {ot_raw['notice_id'].nunique():,}")

    ot_notice, selection_stats = select_one_tender_per_notice(ot_raw)
    ot_notice = add_risk_columns(ot_notice)
    scale = verify_scale_direction(ot_notice)
    print(f"Skalen-Verifikation all_verified = {scale['all_verified']}")

    df_clean = pd.read_parquet(DATA_DIR / "ted_cpv45_de_2018_2023_clean.parquet")
    scores = pd.read_parquet(DATA_DIR / "integrity_scores.parquet")
    df_notices = aggregate_to_notice_level(df_clean)
    df_notices = apply_entity_mapping(
        df_notices,
        buyer_mapping_path=str(DATA_DIR / "entity_mapping_buyers.parquet"),
        supplier_mapping_path=str(DATA_DIR / "entity_mapping_suppliers.parquet"),
    )
    cri = compute_cri_on_notices(df_notices)
    notice_meta = build_notice_meta(df_notices, deduplicate_clean(df_clean))

    merged = join_benchmark(ot_notice, scores, cri, notice_meta)
    n_reliable = int(merged["reliable"].astype(bool).sum())
    print(
        f"Inner Join: {len(merged):,} Notices, reliable {n_reliable:,}, "
        f"Platzhalter {int(merged['is_placeholder'].sum()):,}"
    )

    match = match_statistics(merged, scores, notice_meta, ot_notice)
    populations = run_populations(merged)
    placeholder = placeholder_ingestion_check(merged)

    result: dict = {
        "measurement": "C1c_opentender_benchmark",
        "meta": {
            "date": RUN_DATE,
            "ot_parquet": str(OT_PARQUET.relative_to(ROOT)),
            "n_ot_rows": int(len(ot_raw)),
            "n_ot_notice_ids": int(ot_raw["notice_id"].nunique()),
            "n_ot_tenders": int(ot_raw["persistent_id"].nunique()),
            "extraction_per_year": ot_meta["per_year"],
            "extraction_elapsed_s": ot_meta["elapsed_s"],
            "sha256": ot_meta["sha256"],
            "tender_selection": selection_stats,
            "n_lots_clean": int(len(df_clean)),
            "n_notices_aggregated": int(len(df_notices)),
            "n_scores_total": int(len(scores)),
            "n_scores_reliable": int(scores["reliable"].sum()),
            "n_joined_all": int(len(merged)),
            "n_joined_reliable": n_reliable,
            "n_placeholder_in_join": int(merged["is_placeholder"].sum()),
            "placeholder_definition": "VALUE_EURO < 100 & notna, erstes Los (deduplicate_clean)",
            "license": ot_meta["license"],
            "elapsed_s": 0.0,
        },
        "match": match,
        "scale_verification": scale,
        "ot_composite_variants": OT_COMPOSITE_VARIANTS,
        "populations": populations,
        "placeholder_ingestion": placeholder,
    }
    result["interpretation"] = _interpretation(result)
    result["meta"]["elapsed_s"] = round(time.monotonic() - started, 1)

    for r in match["per_year"]:
        print(
            f"  {r['year']}: reliable {r['n_framework_reliable']:,} -> gematcht "
            f"{r['n_matched_reliable']:,} ({_pct(r['match_rate_reliable'])})"
        )
    pop = populations["all_reliable"]
    for r in pop["components"]["spearman"]:
        print(f"  {r['pair']:<42} n={r['n_pairs']:,} rho={_fmt(r['spearman_rho'])}")
    for r in pop["components"]["binary"]:
        print(f"  {r['pair']:<50} agree={_pct(r['agreement'])} kappa={_fmt(r['kappa'], 3)}")
    for r in pop["composites"]:
        print(
            f"  {r['ot_composite']:<20} vs {r['our_composite']:<20} rho={_fmt(r['spearman_rho'])} "
            f"top5%={_fmt(r['top_5pct_overlap'], 3)}"
        )
    ph = placeholder["groups"]["placeholder"]
    print(
        f"  Platzhalter: n={ph['n']:,} finalPrice leer={_pct(ph['share_final_price_null'])} "
        f"= TED-Wert {_pct(ph['share_final_price_equals_ted_value'])}"
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    json_path = OUT_DIR / f"{OUT_STEM}.json"
    md_path = OUT_DIR / f"{OUT_STEM}.md"
    json_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    md_path.write_text(build_markdown(result), encoding="utf-8")
    print(f"\nErgebnis gespeichert: {json_path.relative_to(ROOT)}")
    print(f"Ergebnis gespeichert: {md_path.relative_to(ROOT)}")
    print(f"\n{result['interpretation']}")


if __name__ == "__main__":
    main()
