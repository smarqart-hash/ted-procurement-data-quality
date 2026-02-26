"""Re-Analyse: Scoring v1.1 vs v1.2 mit allen Cluster/Deepdive-Analysen.

Erzeugt 5 Figuren + Konsolen-Output fuer Memo.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Projekt-Root fuer Imports
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.scoring.compute_scores import (
    aggregate_to_notice_level,
    compute_all_indicators,
    compute_composite_score,
    INDICATOR_COLUMNS,
)
from scripts.scoring.indicators import assign_temporal_cohort
from scripts.scoring.resolve_entities import resolve_scoring_entities
from scripts.analysis.cluster_investigation import (
    find_ope_anomalies,
    find_suspicious_pairs,
    find_splitting_clusters,
    compute_regional_scores,
    NUTS2_LABELS,
)
from scripts.analysis.deepdive import (
    apply_entity_mapping,
    build_network_graph,
    analyze_network_structure,
    render_network_static,
    decompose_regional_scores,
    compute_controlled_comparison,
    validate_ope_top_n,
    detect_buyer_score_shifts,
    compute_buyer_hhi,
)

DATA = PROJECT_ROOT / "data" / "processed"
FIG = PROJECT_ROOT / "notebooks"


def main():
    # =========================================================
    # 1. DATEN LADEN
    # =========================================================
    print("=" * 70)
    print("SCORING v1.2 RE-ANALYSE")
    print("=" * 70)

    print("\n[1/10] Lade Daten...")
    df_full = pd.read_parquet(DATA / "ted_cpv45_de_2018_2023_clean.parquet")
    print(f"  Records: {len(df_full):,}")

    print("[1/10] Aggregiere auf Notice-Ebene...")
    df_notices = aggregate_to_notice_level(df_full)
    print(f"  Notices: {len(df_notices):,}")

    print("[1/10] Entity Resolution...")
    df_notices = resolve_scoring_entities(df_notices, threshold=85)
    df_full_resolved = resolve_scoring_entities(df_full, threshold=85)
    print("  Done")

    n_placeholder = (df_notices["VALUE_EURO"] < 100).sum()
    pct_placeholder = n_placeholder / len(df_notices) * 100
    print(f"\n  Platzhalter (VALUE_EURO < 100): {n_placeholder:,} ({pct_placeholder:.1f}%)")

    # =========================================================
    # 2. SCORES v1.1 vs v1.2
    # =========================================================
    print("\n[2/10] Berechne Scores v1.1 + v1.2...")
    scores_v11 = compute_all_indicators(df_notices, df_full_resolved, min_value_eur=0.0)
    scores_v11 = compute_composite_score(scores_v11)

    scores_v12 = compute_all_indicators(df_notices, df_full_resolved, min_value_eur=100.0)
    scores_v12 = compute_composite_score(scores_v12)

    # COVID-Flag
    dt = pd.to_datetime(df_notices["DT_DISPATCH"], dayfirst=True, errors="coerce")
    _, covid = assign_temporal_cohort(dt, return_covid=True)
    scores_v11["is_covid"] = covid.values
    scores_v12["is_covid"] = covid.values

    print(f"  v1.1: Mean={scores_v11['integrity_index'].mean():.4f}, Coverage={scores_v11['coverage'].mean():.1%}")
    print(f"  v1.2: Mean={scores_v12['integrity_index'].mean():.4f}, Coverage={scores_v12['coverage'].mean():.1%}")

    # Indikator-Vergleich
    print(f"\n{'Indikator':<35} {'v1.1 Mean':>10} {'v1.2 Mean':>10} {'v1.1 Cov':>10} {'v1.2 Cov':>10} {'Delta':>8}")
    print("-" * 85)
    for col in INDICATOR_COLUMNS:
        if col in scores_v11.columns:
            m11 = scores_v11[col].mean()
            m12 = scores_v12[col].mean()
            c11 = scores_v11[col].notna().mean()
            c12 = scores_v12[col].notna().mean()
            delta = m12 - m11
            print(f"  {col:<33} {m11:>10.4f} {m12:>10.4f} {c11:>10.1%} {c12:>10.1%} {delta:>+8.4f}")

    idx_delta = scores_v12["integrity_index"].mean() - scores_v11["integrity_index"].mean()
    print(f"\n  {'integrity_index':<33} {scores_v11['integrity_index'].mean():>10.4f} {scores_v12['integrity_index'].mean():>10.4f} {'':>10} {'':>10} {idx_delta:>+8.4f}")
    print(f"  {'reliable (>=50%)':<33} {scores_v11['reliable'].mean():>10.1%} {scores_v12['reliable'].mean():>10.1%}")

    # =========================================================
    # 3. FIGUR 1: Delta-Verteilung
    # =========================================================
    print("\n[3/10] Figur 1: Score-Delta Verteilung...")
    delta_scores = scores_v12["integrity_index"] - scores_v11["integrity_index"]
    delta_nonzero = delta_scores[delta_scores != 0]

    print(f"  Records mit Delta != 0: {len(delta_nonzero):,} ({len(delta_nonzero)/len(delta_scores)*100:.1f}%)")
    print(f"  Mean Delta: {delta_nonzero.mean():+.4f}")

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))

    # A: Histogram
    axes[0].hist(delta_nonzero, bins=80, color="#2c3e50", alpha=0.8, edgecolor="white")
    axes[0].axvline(0, color="#e74c3c", linestyle="--", linewidth=2)
    axes[0].axvline(delta_nonzero.mean(), color="#f39c12", linestyle="-", linewidth=2,
                    label=f"Mean {delta_nonzero.mean():+.4f}")
    axes[0].set_xlabel("Score-Delta (v1.2 - v1.1)")
    axes[0].set_ylabel("Anzahl Notices")
    axes[0].set_title("A: Verteilung Score-Delta")
    axes[0].legend()

    # B: Scatterplot
    rng = np.random.default_rng(42)
    sample_idx = rng.choice(len(scores_v11), size=min(5000, len(scores_v11)), replace=False)
    axes[1].scatter(
        scores_v11["integrity_index"].iloc[sample_idx],
        scores_v12["integrity_index"].iloc[sample_idx],
        alpha=0.15, s=3, c="#2c3e50",
    )
    axes[1].plot([0, 1], [0, 1], "r--", linewidth=1, label="Identitaet")
    axes[1].set_xlabel("Integrity Index v1.1")
    axes[1].set_ylabel("Integrity Index v1.2")
    axes[1].set_title("B: Score-Korrelation (n=5000 Sample)")
    axes[1].legend()

    # C: Coverage
    cov_change = scores_v12["coverage"] - scores_v11["coverage"]
    cov_bins = pd.cut(cov_change, bins=[-1, -0.01, 0.01, 1], labels=["Gesunken", "Gleich", "Gestiegen"])
    cov_counts = cov_bins.value_counts()
    colors_cov = ["#e74c3c", "#95a5a6", "#27ae60"]
    axes[2].bar(cov_counts.index.astype(str), cov_counts.values, color=colors_cov)
    for i, (label, count) in enumerate(cov_counts.items()):
        axes[2].text(i, count + 100, f"{count:,}\n({count/len(cov_change)*100:.1f}%)", ha="center", fontsize=9)
    axes[2].set_ylabel("Anzahl Notices")
    axes[2].set_title("C: Coverage-Veraenderung v1.1 -> v1.2")

    plt.suptitle("Scoring v1.1 -> v1.2: Impact Assessment", fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig(FIG / "fig_06_v12_delta.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  Gespeichert: fig_06_v12_delta.png")

    # =========================================================
    # 4. OPE-ANOMALIEN
    # =========================================================
    print("\n[4/10] OPE-Anomalien...")
    # Meta aus df_full (hat alle Spalten inkl. NUTS, TOWN)
    # Aggregiere auf Notice-Ebene: first() fuer kategorische Spalten
    meta_cols_full = ["ID_NOTICE_CAN", "TOP_TYPE", "CAE_NAME", "WIN_NAME", "VALUE_EURO",
                      "CPV", "YEAR", "TAL_LOCATION_NUTS", "CAE_TOWN", "DT_DISPATCH",
                      "AWARD_EST_VALUE_EURO", "NUMBER_OFFERS", "DT_AWARD"]
    meta_cols_full = [c for c in meta_cols_full if c in df_full.columns]
    meta = df_full[meta_cols_full].drop_duplicates(subset=["ID_NOTICE_CAN"], keep="first").copy()

    meta = apply_entity_mapping(
        meta,
        buyer_mapping_path=str(DATA / "entity_mapping_buyers.parquet"),
        supplier_mapping_path=str(DATA / "entity_mapping_suppliers.parquet"),
    )

    ope_v11 = find_ope_anomalies(scores_v11, meta, percentile=0.95)
    ope_v12 = find_ope_anomalies(scores_v12, meta, percentile=0.95)

    print(f"  OPE-Anomalien v1.1: {len(ope_v11)}")
    print(f"  OPE-Anomalien v1.2: {len(ope_v12)}")

    validated_v11 = validate_ope_top_n(ope_v11, meta, top_n=50, min_value_eur=100.0)
    validated_v12 = validate_ope_top_n(ope_v12, meta, top_n=50, min_value_eur=100.0)

    for label, validated in [("v1.1", validated_v11), ("v1.2", validated_v12)]:
        if not validated.empty:
            cls_counts = validated["classification"].value_counts()
            print(f"\n  Top-50 OPE {label}:")
            for cls, cnt in cls_counts.items():
                print(f"    {cls}: {cnt} ({cnt/len(validated)*100:.0f}%)")

    # =========================================================
    # 5. FIGUR 2: OPE-Klassifikation
    # =========================================================
    print("\n[5/10] Figur 2: OPE-Klassifikation...")
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    class_colors = {
        "plausible_anomaly": "#27ae60",
        "inconclusive": "#f39c12",
        "likely_artifact": "#e74c3c",
    }
    class_order = ["plausible_anomaly", "inconclusive", "likely_artifact"]

    for ax, validated, version in [(axes[0], validated_v11, "v1.1"), (axes[1], validated_v12, "v1.2")]:
        if validated.empty:
            ax.text(0.5, 0.5, "Keine Daten", ha="center", va="center", transform=ax.transAxes)
            ax.set_title(f"Top-50 OPE-Anomalien ({version})")
            continue
        counts = validated["classification"].value_counts()
        labels = [c for c in class_order if c in counts.index]
        vals = [counts[c] for c in labels]
        cols = [class_colors[c] for c in labels]
        bars = ax.bar(range(len(labels)), vals, color=cols)
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels([l.replace("_", "\n") for l in labels], fontsize=9)
        for bar, val in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                    f"{val}", ha="center", fontsize=11, fontweight="bold")
        ax.set_ylabel("Anzahl")
        ax.set_title(f"Top-50 OPE-Anomalien ({version})")
        ax.set_ylim(0, max(vals) * 1.2 if vals else 10)

    plt.suptitle("OPE-Anomalie-Klassifikation: v1.1 vs v1.2", fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig(FIG / "fig_06_ope_classification.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  Gespeichert: fig_06_ope_classification.png")

    # =========================================================
    # 6. REGIONALE ANALYSE
    # =========================================================
    print("\n[6/10] Regionale Analyse...")
    regional_v11 = compute_regional_scores(scores_v11, meta, level="nuts2", min_count=10)
    regional_v12 = compute_regional_scores(scores_v12, meta, level="nuts2", min_count=10)

    regional_comp = regional_v11[["region", "count", "mean_score"]].rename(
        columns={"mean_score": "mean_v11"},
    ).merge(
        regional_v12[["region", "mean_score"]].rename(columns={"mean_score": "mean_v12"}),
        on="region", how="outer",
    )
    regional_comp["delta"] = regional_comp["mean_v12"] - regional_comp["mean_v11"]
    regional_comp["label"] = regional_comp["region"].map(NUTS2_LABELS)
    regional_comp = regional_comp.sort_values("delta", ascending=True)

    print(f"\n  {'Region':<25} {'n':>6} {'v1.1':>8} {'v1.2':>8} {'Delta':>8}")
    print("  " + "-" * 55)
    for _, row in regional_comp.iterrows():
        label = row["label"] if pd.notna(row["label"]) else row["region"]
        print(f"  {label:<25} {int(row['count']):>6} {row['mean_v11']:>8.4f} {row['mean_v12']:>8.4f} {row['delta']:>+8.4f}")

    # Dekomposition v1.2
    decomp_v12 = decompose_regional_scores(scores_v12, meta, level="nuts2", min_count=50)
    if not decomp_v12.empty:
        print(f"\n  Regionale Dekomposition v1.2 (Top-5):")
        for _, row in decomp_v12.head(5).iterrows():
            label = NUTS2_LABELS.get(row["region"], row["region"])
            print(f"    {label:<25} Score={row['mean_score']:.4f} Dominant={row['dominant_indicator']}")

    # Kontrollierter Vergleich OPE-only v1.2
    controlled_v12 = compute_controlled_comparison(
        scores_v12, meta, control_var="TOP_TYPE", level="nuts2", min_count=30,
    )
    ope_controlled = controlled_v12[controlled_v12["control_value"] == "OPE"].copy()
    ope_controlled["label"] = ope_controlled["region"].map(NUTS2_LABELS)

    if not ope_controlled.empty:
        print(f"\n  OPE-Only Vergleich v1.2 (Top-5):")
        for _, row in ope_controlled.sort_values("mean_score", ascending=False).head(5).iterrows():
            label = row["label"] if pd.notna(row["label"]) else row["region"]
            print(f"    {label:<25} n={int(row['count']):>5} OPE-Mean={row['mean_score']:.4f}")

    # =========================================================
    # 7. FIGUR 3: Regionales Ranking
    # =========================================================
    print("\n[7/10] Figur 3: Regionales Ranking...")
    fig, axes = plt.subplots(1, 2, figsize=(16, 7))

    # A: Slope-Chart
    ax = axes[0]
    comp = regional_comp.dropna(subset=["label"]).copy()
    comp["rank_v11"] = comp["mean_v11"].rank(ascending=False)
    comp["rank_v12"] = comp["mean_v12"].rank(ascending=False)

    for _, row in comp.iterrows():
        color = "#e74c3c" if abs(row["rank_v12"] - row["rank_v11"]) >= 3 else "#95a5a6"
        ax.plot([0, 1], [row["rank_v11"], row["rank_v12"]], color=color, alpha=0.7, linewidth=2)
        ax.text(-0.05, row["rank_v11"], row["label"][:15], ha="right", fontsize=7, va="center")
        ax.text(1.05, row["rank_v12"], row["label"][:15], ha="left", fontsize=7, va="center")

    ax.set_xlim(-0.4, 1.4)
    ax.set_ylim(comp[["rank_v11", "rank_v12"]].max().max() + 1, 0)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["v1.1 Rang", "v1.2 Rang"])
    ax.set_ylabel("Rang (1 = hoechster Score)")
    ax.set_title("A: Ranking-Veraenderung pro Bundesland")

    # B: Delta-Barplot
    ax = axes[1]
    comp_sorted = comp.sort_values("delta")
    colors_bar = ["#e74c3c" if d < 0 else "#27ae60" for d in comp_sorted["delta"]]
    ax.barh(range(len(comp_sorted)), comp_sorted["delta"], color=colors_bar, alpha=0.8)
    ax.set_yticks(range(len(comp_sorted)))
    ax.set_yticklabels(comp_sorted["label"], fontsize=8)
    ax.axvline(0, color="black", linewidth=0.5)
    ax.set_xlabel("Score-Delta (v1.2 - v1.1)")
    ax.set_title("B: Score-Delta pro Bundesland")

    plt.suptitle("Regionale Scores: v1.1 vs v1.2 (VALUE-Filter Impact)", fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig(FIG / "fig_06_regional_delta.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  Gespeichert: fig_06_regional_delta.png")

    # =========================================================
    # 8. SUSPICIOUS PAIRS + NETZWERK
    # =========================================================
    print("\n[8/10] Suspicious Pairs + Netzwerk...")
    pairs_v11 = find_suspicious_pairs(scores_v11, meta, min_count=3, min_score=0.35, min_value_eur=0.0)
    pairs_v12 = find_suspicious_pairs(scores_v12, meta, min_count=3, min_score=0.35, min_value_eur=100.0)

    print(f"  Suspicious Pairs v1.1: {len(pairs_v11)}")
    print(f"  Suspicious Pairs v1.2: {len(pairs_v12)}")

    if not pairs_v12.empty:
        print(f"\n  Top-10 Pairs v1.2:")
        for _, row in pairs_v12.head(10).iterrows():
            print(f"    {str(row['CAE_NAME'])[:30]:<32} <-> {str(row['WIN_NAME'])[:30]:<32} n={int(row['count']):>3} Score={row['mean_score']:.3f}")

    G = build_network_graph(pairs_v12, top_n=80)
    analysis = analyze_network_structure(G)
    print(f"\n  Netzwerk: {analysis['metrics']['n_nodes']} Nodes, {analysis['metrics']['n_edges']} Kanten")
    print(f"  Komponenten: {analysis['metrics']['n_components']}, Modularitaet: {analysis['metrics']['modularity']:.3f}")

    if G.number_of_nodes() > 0:
        render_network_static(G, analysis, str(FIG / "fig_06_network_v12.png"))
        print("  Gespeichert: fig_06_network_v12.png")

    # =========================================================
    # 9. HHI + FIGUR 4
    # =========================================================
    print("\n[9/10] HHI-Analyse...")
    hhi_v11 = compute_buyer_hhi(meta, min_awards=5, min_value_eur=0.0)
    hhi_v12 = compute_buyer_hhi(meta, min_awards=5, min_value_eur=100.0)

    print(f"  HHI v1.1: {len(hhi_v11)} Buyer, Median={hhi_v11['hhi'].median():.4f}")
    print(f"  HHI v1.2: {len(hhi_v12)} Buyer, Median={hhi_v12['hhi'].median():.4f}")

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    axes[0].hist(hhi_v11["hhi"], bins=40, alpha=0.5, label=f"v1.1 (n={len(hhi_v11)})", color="#3498db")
    axes[0].hist(hhi_v12["hhi"], bins=40, alpha=0.5, label=f"v1.2 (n={len(hhi_v12)})", color="#e74c3c")
    axes[0].axvline(hhi_v11["hhi"].median(), color="#3498db", linestyle="--", linewidth=2)
    axes[0].axvline(hhi_v12["hhi"].median(), color="#e74c3c", linestyle="--", linewidth=2)
    axes[0].set_xlabel("HHI")
    axes[0].set_ylabel("Anzahl Buyer")
    axes[0].set_title("A: HHI-Verteilung")
    axes[0].legend()

    # HHI vs Score
    if not hhi_v12.empty:
        buyer_scores = scores_v12.merge(
            meta[["ID_NOTICE_CAN", "CAE_NAME"]].drop_duplicates(),
            on="ID_NOTICE_CAN", how="left",
        ).groupby("CAE_NAME")["integrity_index"].mean().reset_index()
        buyer_scores.columns = ["CAE_NAME", "mean_integrity"]

        hhi_with_score = hhi_v12.merge(buyer_scores, on="CAE_NAME", how="left")
        axes[1].scatter(hhi_with_score["hhi"], hhi_with_score["mean_integrity"],
                        alpha=0.3, s=10, c="#2c3e50")
        axes[1].set_xlabel("HHI (Marktkonzentration)")
        axes[1].set_ylabel("Mean Integrity Index")
        axes[1].set_title("B: HHI vs Integrity Score (v1.2)")

        valid_hhi = hhi_with_score.dropna(subset=["mean_integrity"])
        if len(valid_hhi) > 10:
            corr = valid_hhi["hhi"].corr(valid_hhi["mean_integrity"])
            axes[1].text(0.05, 0.95, f"r = {corr:.3f}", transform=axes[1].transAxes,
                         fontsize=11, verticalalignment="top",
                         bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.5))
            print(f"  HHI-Score Korrelation: r={corr:.3f}")

    plt.suptitle("Marktkonzentration (HHI): v1.1 vs v1.2", fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig(FIG / "fig_06_hhi_comparison.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  Gespeichert: fig_06_hhi_comparison.png")

    # =========================================================
    # 10. PLATZHALTER-IMPACT + TEMPORAL + SPLITTING
    # =========================================================
    print("\n[10/10] Platzhalter-Impact + Temporal + Splitting...")

    # Platzhalter pro Region
    meta_nuts = meta.copy()
    meta_nuts["nuts2"] = meta_nuts["TAL_LOCATION_NUTS"].astype(str).str[:3]
    meta_nuts["is_placeholder"] = meta_nuts["VALUE_EURO"] < 100

    ph_by_region = (
        meta_nuts.groupby("nuts2")
        .agg(total=("is_placeholder", "count"), n_placeholder=("is_placeholder", "sum"))
        .reset_index()
    )
    ph_by_region["pct"] = ph_by_region["n_placeholder"] / ph_by_region["total"] * 100
    ph_by_region["label"] = ph_by_region["nuts2"].map(NUTS2_LABELS)

    print(f"\n  {'Region':<25} {'Total':>8} {'Platzhalter':>12} {'Anteil':>8}")
    print("  " + "-" * 55)
    for _, row in ph_by_region.sort_values("pct", ascending=False).iterrows():
        label = row["label"] if pd.notna(row["label"]) else row["nuts2"]
        print(f"  {label:<25} {int(row['total']):>8} {int(row['n_placeholder']):>12} {row['pct']:>7.1f}%")

    # Figur 5: Platzhalter-Impact
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    p = ph_by_region.dropna(subset=["label"]).sort_values("pct")
    colors_ph = ["#e74c3c" if pct > 20 else "#f39c12" if pct > 10 else "#27ae60" for pct in p["pct"]]
    axes[0].barh(range(len(p)), p["pct"], color=colors_ph, alpha=0.8)
    axes[0].set_yticks(range(len(p)))
    axes[0].set_yticklabels(p["label"], fontsize=8)
    axes[0].axvline(p["pct"].mean(), color="black", linestyle="--", linewidth=1,
                    label=f"Mittel: {p['pct'].mean():.1f}%")
    axes[0].set_xlabel("Platzhalter-Anteil (%)")
    axes[0].set_title("A: VALUE_EURO < 100 EUR pro Bundesland")
    axes[0].legend(fontsize=8)

    merged_ph = ph_by_region.merge(
        regional_comp[["region", "delta"]], left_on="nuts2", right_on="region", how="inner",
    )
    if not merged_ph.empty:
        axes[1].scatter(merged_ph["pct"], merged_ph["delta"], s=merged_ph["total"]/20,
                        alpha=0.7, c="#2c3e50", edgecolors="white")
        for _, row in merged_ph.iterrows():
            if pd.notna(row["label"]):
                axes[1].annotate(row["label"][:12], (row["pct"], row["delta"]), fontsize=7, alpha=0.8)

        valid_ph = merged_ph.dropna(subset=["pct", "delta"])
        if len(valid_ph) > 3:
            z = np.polyfit(valid_ph["pct"], valid_ph["delta"], 1)
            p_line = np.poly1d(z)
            x_range = np.linspace(valid_ph["pct"].min(), valid_ph["pct"].max(), 50)
            axes[1].plot(x_range, p_line(x_range), "r--", alpha=0.5,
                         label=f"Trend (slope={z[0]:.4f})")
            corr_ph = valid_ph["pct"].corr(valid_ph["delta"])
            axes[1].text(0.05, 0.05, f"r = {corr_ph:.3f}", transform=axes[1].transAxes,
                         fontsize=11, bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.5))
            print(f"\n  Platzhalter-Delta Korrelation: r={corr_ph:.3f}")
        axes[1].legend(fontsize=8)

    axes[1].axhline(0, color="black", linewidth=0.5)
    axes[1].set_xlabel("Platzhalter-Anteil (%)")
    axes[1].set_ylabel("Score-Delta (v1.2 - v1.1)")
    axes[1].set_title("B: Platzhalter-Anteil vs Score-Veraenderung")

    plt.suptitle("Platzhalter-Verteilung und ihr Effekt auf Scores", fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig(FIG / "fig_06_placeholder_impact.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  Gespeichert: fig_06_placeholder_impact.png")

    # Temporal Shifts
    shifts_v12 = detect_buyer_score_shifts(scores_v12, meta, min_tenders=10)
    print(f"\n  Score-Shifts v1.2: {len(shifts_v12)} Buyer")
    if not shifts_v12.empty:
        n_covid = shifts_v12["is_covid_shift"].sum()
        print(f"  COVID-Shifts: {n_covid} ({n_covid/len(shifts_v12)*100:.1f}%)")
        print(f"\n  Top-5 Score-Shifts:")
        for _, row in shifts_v12.head(5).iterrows():
            print(f"    {str(row['CAE_NAME'])[:35]:<37} {row['period_before']}->{row['period_after']} Delta={row['delta']:+.3f}")

    # Splitting
    splitting = find_splitting_clusters(scores_v12, meta, min_splitting_score=0.3)
    print(f"\n  Splitting-Cluster v1.2: {len(splitting)}")
    if not splitting.empty:
        print(f"  Top-5 Schwellenwert-Naehe:")
        for _, row in splitting.head(5).iterrows():
            print(f"    {str(row['CAE_NAME'])[:35]:<37} Summe={row['cluster_sum']:>12,.0f} Naehe={row['threshold_proximity_pct']:.1f}%")

    # =========================================================
    # SPEICHERN
    # =========================================================
    print("\n" + "=" * 70)
    print("SPEICHERE SCORES")
    print("=" * 70)

    import shutil
    scores_path = DATA / "integrity_scores.parquet"
    backup_path = DATA / "integrity_scores_v1.1.parquet"

    if scores_path.exists() and not backup_path.exists():
        shutil.copy2(scores_path, backup_path)
        print(f"  Backup: {backup_path}")

    scores_v12.to_parquet(scores_path, index=False)
    print(f"  v1.2 Scores gespeichert: {scores_path}")
    print(f"  Records: {len(scores_v12):,}")
    print(f"  Mean Integrity Index: {scores_v12['integrity_index'].mean():.4f}")
    print(f"  Reliable: {scores_v12['reliable'].mean():.1%}")

    # =========================================================
    # ZUSAMMENFASSUNG
    # =========================================================
    print("\n" + "=" * 70)
    print("ZUSAMMENFASSUNG")
    print("=" * 70)
    print(f"  Score-Delta Mean: {delta_scores.mean():+.4f}")
    print(f"  Records veraendert: {(delta_scores != 0).sum():,} ({(delta_scores != 0).mean()*100:.1f}%)")
    print(f"  OPE v1.1->v1.2: {len(ope_v11)} -> {len(ope_v12)}")
    if not validated_v12.empty:
        n_plaus = (validated_v12["classification"] == "plausible_anomaly").sum()
        print(f"  OPE Top-50 plausibel: {n_plaus} ({n_plaus/len(validated_v12)*100:.0f}%)")
    print(f"  Suspicious Pairs: {len(pairs_v11)} -> {len(pairs_v12)}")
    print(f"  HHI Median: {hhi_v11['hhi'].median():.4f} -> {hhi_v12['hhi'].median():.4f}")
    print(f"\n  Figuren: fig_06_v12_delta.png, fig_06_ope_classification.png,")
    print(f"           fig_06_regional_delta.png, fig_06_hhi_comparison.png,")
    print(f"           fig_06_placeholder_impact.png, fig_06_network_v12.png")


if __name__ == "__main__":
    main()
