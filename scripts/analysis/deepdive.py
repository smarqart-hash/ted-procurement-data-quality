"""Deepdive-Analysen: Netzwerk, regionale Dekomposition, OPE-Validierung.

Stufe 1 (Desk Research), Phase 4a.
Arbeitet mit integrity_scores.parquet + ted_cpv45_de_2018_2023_clean.parquet.
"""

import networkx as nx
import numpy as np
import pandas as pd

# Re-Use aus cluster_investigation
from scripts.analysis.cluster_investigation import IND_COLS, IND_LABELS


def apply_entity_mapping(
    meta: pd.DataFrame,
    buyer_mapping_path: str | None = None,
    supplier_mapping_path: str | None = None,
) -> pd.DataFrame:
    """Wendet Entity-Resolution-Mappings auf meta-DataFrame an.

    Liest fertige Mapping-Dateien (raw_name → canonical_name) und fuegt
    CAE_NAME_RESOLVED / WIN_NAME_RESOLVED hinzu.
    Fallback: Originalname wenn kein Mapping vorhanden.

    Args:
        meta: DataFrame mit CAE_NAME und/oder WIN_NAME
        buyer_mapping_path: Pfad zu entity_mapping_buyers.parquet
        supplier_mapping_path: Pfad zu entity_mapping_suppliers.parquet

    Returns:
        Kopie von meta mit zusaetzlichen Spalten CAE_NAME_RESOLVED, WIN_NAME_RESOLVED
    """
    from scripts.utils.redact_contacts import redact_contact_details

    result = meta.copy()

    def _lookup(mapping_path: str) -> dict[str, str]:
        # Published mappings carry contact-redacted keys; redacting both sides keeps the
        # lookup exact for names without contact details and correct for the rest.
        mapping = pd.read_parquet(mapping_path)
        keys = mapping["raw_name"].map(redact_contact_details)
        table: dict[str, str] = {}
        ambiguous: set[str] = set()
        for key, canonical in zip(keys, mapping["canonical_name"]):
            if key in table and table[key] != canonical:
                ambiguous.add(key)
            table.setdefault(key, canonical)
        for key in ambiguous:
            table.pop(key, None)
        return table

    # Buyer-Mapping
    if buyer_mapping_path and "CAE_NAME" in result.columns:
        name_to_canonical = _lookup(buyer_mapping_path)
        result["CAE_NAME_RESOLVED"] = result["CAE_NAME"].map(
            lambda x: name_to_canonical.get(redact_contact_details(x), x)
        )
    elif "CAE_NAME" in result.columns:
        result["CAE_NAME_RESOLVED"] = result["CAE_NAME"]

    # Supplier-Mapping
    if supplier_mapping_path and "WIN_NAME" in result.columns:
        name_to_canonical = _lookup(supplier_mapping_path)
        result["WIN_NAME_RESOLVED"] = result["WIN_NAME"].map(
            lambda x: name_to_canonical.get(redact_contact_details(x), x)
        )
    elif "WIN_NAME" in result.columns:
        result["WIN_NAME_RESOLVED"] = result["WIN_NAME"]

    return result


# ---------------------------------------------------------------------------
# Task 1: Netzwerk-Analyse
# ---------------------------------------------------------------------------


def build_network_graph(
    pairs: pd.DataFrame,
    top_n: int = 100,
    exclude_buyers: list[str] | None = None,
) -> nx.Graph:
    """Baut bipartiten Netzwerk-Graph aus Buyer-Supplier-Paaren.

    Args:
        pairs: Output von find_suspicious_pairs() —
               CAE_NAME, WIN_NAME, count, mean_score, total_value
        top_n: Anzahl der Top-Paare (nach count) fuer den Graph
        exclude_buyers: Optionale Liste von Buyer-Namen zum Ausschliessen
                        (z.B. Bundesbank zur Verzerrungsreduktion)

    Returns:
        networkx.Graph mit node-Attributen (type='buyer'|'supplier', degree)
        und edge-Attributen (count, mean_score, total_value)
    """
    G = nx.Graph()

    if pairs.empty:
        return G

    filtered = pairs.copy()
    if exclude_buyers:
        filtered = filtered[~filtered["CAE_NAME"].isin(exclude_buyers)]

    # Top-N nach count
    top_pairs = filtered.nlargest(top_n, "count")

    for _, row in top_pairs.iterrows():
        buyer = row["CAE_NAME"]
        supplier = row["WIN_NAME"]

        if buyer not in G:
            G.add_node(buyer, type="buyer")
        if supplier not in G:
            G.add_node(supplier, type="supplier")

        G.add_edge(
            buyer,
            supplier,
            count=int(row["count"]),
            mean_score=float(row["mean_score"]),
            total_value=float(row["total_value"]),
        )

    return G


def analyze_network_structure(G: nx.Graph) -> dict:
    """Berechnet Netzwerk-Metriken: Connected Components, Hub-Nodes, Communities.

    Args:
        G: networkx.Graph aus build_network_graph()

    Returns:
        dict mit:
        - components: list[set] — Connected Components, sortiert nach Groesse
        - hub_buyers: DataFrame — Top-Buyer nach Degree
        - hub_suppliers: DataFrame — Top-Supplier nach Degree
        - communities: list[set] — Louvain-Communities
        - metrics: dict — n_nodes, n_edges, density, n_components, modularity
    """
    # Connected Components
    components = sorted(nx.connected_components(G), key=len, reverse=True)

    # Hub-Detection nach Typ
    buyer_degrees = [
        {"node": n, "degree": G.degree(n)}
        for n in G.nodes
        if G.nodes[n].get("type") == "buyer"
    ]
    supplier_degrees = [
        {"node": n, "degree": G.degree(n)}
        for n in G.nodes
        if G.nodes[n].get("type") == "supplier"
    ]

    hub_buyers = (
        pd.DataFrame(buyer_degrees)
        .sort_values("degree", ascending=False)
        .reset_index(drop=True)
        if buyer_degrees
        else pd.DataFrame(columns=["node", "degree"])
    )
    hub_suppliers = (
        pd.DataFrame(supplier_degrees)
        .sort_values("degree", ascending=False)
        .reset_index(drop=True)
        if supplier_degrees
        else pd.DataFrame(columns=["node", "degree"])
    )

    # Community Detection (Louvain, deterministisch mit seed)
    if G.number_of_nodes() > 0:
        communities = list(nx.community.louvain_communities(G, seed=42))
        modularity = nx.community.modularity(G, communities)
    else:
        communities = []
        modularity = 0.0

    metrics = {
        "n_nodes": G.number_of_nodes(),
        "n_edges": G.number_of_edges(),
        "density": nx.density(G),
        "n_components": len(components),
        "modularity": modularity,
    }

    return {
        "components": components,
        "hub_buyers": hub_buyers,
        "hub_suppliers": hub_suppliers,
        "communities": communities,
        "metrics": metrics,
    }


def render_network_static(
    G: nx.Graph,
    analysis: dict,
    output_path: str,
) -> None:
    """Erzeugt statischen Netzwerk-Graph (matplotlib).

    Layout: Force-directed (spring_layout)
    Node-Groesse: proportional zu Degree
    Node-Farbe: Rot=Buyer, Blau=Supplier
    Edge-Breite: proportional zu count
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if G.number_of_nodes() == 0:
        return

    pos = nx.spring_layout(G, seed=42, k=2.0)

    # Node-Attribute
    node_colors = [
        "#e74c3c" if G.nodes[n].get("type") == "buyer" else "#3498db"
        for n in G.nodes
    ]
    node_sizes = [max(100, G.degree(n) * 200) for n in G.nodes]

    # Edge-Attribute
    edge_widths = [G.edges[e].get("count", 1) * 0.3 for e in G.edges]

    fig, ax = plt.subplots(figsize=(16, 12))

    nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.3, width=edge_widths, edge_color="#999")
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=node_colors, node_size=node_sizes, alpha=0.8)

    # Labels nur fuer Nodes mit Degree >= 2
    labels = {n: n[:30] for n in G.nodes if G.degree(n) >= 2}
    nx.draw_networkx_labels(G, pos, labels, ax=ax, font_size=7)

    ax.set_title(
        f"Buyer-Supplier-Netzwerk ({analysis['metrics']['n_nodes']} Nodes, "
        f"{analysis['metrics']['n_edges']} Kanten, "
        f"{analysis['metrics']['n_components']} Komponenten)",
        fontsize=14,
    )

    # Legende
    from matplotlib.lines import Line2D

    legend_elements = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#e74c3c", markersize=10, label="Buyer"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#3498db", markersize=10, label="Supplier"),
    ]
    ax.legend(handles=legend_elements, loc="upper left")

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()


def render_network_interactive(
    G: nx.Graph,
    analysis: dict,
    output_path: str,
) -> None:
    """Erzeugt interaktiven Netzwerk-Graph (plotly HTML).

    Hover: Node-Name, Typ, Degree, Mean-Score der Kanten
    Zoom/Pan: Standard plotly Interaktion
    """
    import plotly.graph_objects as go

    if G.number_of_nodes() == 0:
        return

    pos = nx.spring_layout(G, seed=42, k=2.0)

    # Edge-Traces
    edge_x, edge_y = [], []
    for u, v in G.edges:
        x0, y0 = pos[u]
        x1, y1 = pos[v]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        mode="lines",
        line={"width": 0.5, "color": "#888"},
        hoverinfo="none",
    )

    # Node-Traces (getrennt nach Typ)
    traces = [edge_trace]
    for node_type, color, label in [("buyer", "#e74c3c", "Buyer"), ("supplier", "#3498db", "Supplier")]:
        nodes = [n for n in G.nodes if G.nodes[n].get("type") == node_type]
        if not nodes:
            continue

        node_x = [pos[n][0] for n in nodes]
        node_y = [pos[n][1] for n in nodes]
        node_text = []
        for n in nodes:
            degree = G.degree(n)
            # Mittlerer Score der verbundenen Kanten
            edge_scores = [G.edges[e]["mean_score"] for e in G.edges(n)]
            avg_score = np.mean(edge_scores) if edge_scores else 0
            node_text.append(
                f"{n}<br>Typ: {label}<br>Degree: {degree}<br>"
                f"Mean Score (Kanten): {avg_score:.3f}"
            )

        sizes = [max(8, G.degree(n) * 5) for n in nodes]

        traces.append(go.Scatter(
            x=node_x, y=node_y,
            mode="markers",
            name=label,
            marker={"size": sizes, "color": color, "opacity": 0.8},
            text=node_text,
            hoverinfo="text",
        ))

    fig = go.Figure(data=traces)
    fig.update_layout(
        title=(
            f"Buyer-Supplier-Netzwerk ({analysis['metrics']['n_nodes']} Nodes, "
            f"{analysis['metrics']['n_edges']} Kanten)"
        ),
        showlegend=True,
        xaxis={"showgrid": False, "zeroline": False, "showticklabels": False},
        yaxis={"showgrid": False, "zeroline": False, "showticklabels": False},
        width=1200,
        height=900,
    )
    fig.write_html(output_path)


# ---------------------------------------------------------------------------
# Task 2: Regionale Score-Dekomposition
# ---------------------------------------------------------------------------


def decompose_regional_scores(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    level: str = "nuts2",
    min_count: int = 50,
) -> pd.DataFrame:
    """Zerlegt regionale Score-Unterschiede in Indikator-Beitraege.

    Fuer jede Region: Mean pro Indikator + Verfahrensart-Mix + CPV-Diversitaet.
    Beantwortet: Ist Bremens hoher Score strukturell oder verhaltensbedingt?

    Args:
        scores: DataFrame mit ID_NOTICE_CAN, integrity_index, ind_*-Spalten
        meta: DataFrame mit ID_NOTICE_CAN, TAL_LOCATION_NUTS, CAE_TOWN, TOP_TYPE, CPV
        level: "nuts2" oder "town"
        min_count: Mindestanzahl pro Region

    Returns:
        DataFrame mit region, count, mean_score, mean_{ind} pro Indikator,
        procedure_mix (dict), cpv_diversity, dominant_indicator, top_buyers (list)
    """
    score_cols = ["ID_NOTICE_CAN", "integrity_index"] + [
        c for c in IND_COLS if c in scores.columns
    ]
    meta_cols = ["ID_NOTICE_CAN", "TAL_LOCATION_NUTS", "CAE_TOWN", "TOP_TYPE", "CPV"]
    meta_cols = [c for c in meta_cols if c in meta.columns]

    merged = scores[score_cols].merge(
        meta[meta_cols], on="ID_NOTICE_CAN", how="inner"
    )

    # Region extrahieren
    if level == "nuts2":
        merged["region"] = merged["TAL_LOCATION_NUTS"].astype(str).str[:3]
    elif level == "town":
        merged["region"] = merged["CAE_TOWN"]
    else:
        raise ValueError(f"Unbekanntes Level: {level}")

    # NaN-Regionen ausschliessen
    merged = merged[merged["region"].notna() & (merged["region"] != "nan")]

    rows = []
    for region, group in merged.groupby("region"):
        if len(group) < min_count:
            continue

        row = {
            "region": region,
            "count": len(group),
            "mean_score": group["integrity_index"].mean(),
        }

        # Mean pro Indikator
        available_inds = [c for c in IND_COLS if c in group.columns]
        dominant_val = 0.0
        dominant_name = "keine"
        for col in available_inds:
            label = IND_LABELS.get(col, col)
            mean_val = group[col].mean()
            row[f"mean_{label}"] = mean_val
            if mean_val > dominant_val:
                dominant_val = mean_val
                dominant_name = label

        row["dominant_indicator"] = dominant_name

        # Verfahrensart-Mix
        if "TOP_TYPE" in group.columns:
            type_counts = group["TOP_TYPE"].value_counts(normalize=True)
            row["procedure_mix"] = type_counts.to_dict()

        # CPV-Diversitaet (5-stellige Division)
        if "CPV" in group.columns:
            cpv_divs = group["CPV"].astype(str).str[:5].nunique()
            row["cpv_diversity"] = cpv_divs

        # Top-5-Buyer nach Vergabeanzahl
        if "CAE_TOWN" in meta.columns or level == "nuts2":
            buyer_col = "CAE_NAME" if "CAE_NAME" in merged.columns else None
            if buyer_col is None and "CAE_NAME" in meta.columns:
                # Buyer-Name aus meta holen
                group_with_buyer = group.merge(
                    meta[["ID_NOTICE_CAN", "CAE_NAME"]].drop_duplicates(),
                    on="ID_NOTICE_CAN",
                    how="left",
                )
                top_buyers = (
                    group_with_buyer["CAE_NAME"]
                    .value_counts()
                    .head(5)
                    .index.tolist()
                )
            else:
                top_buyers = []
            row["top_buyers"] = top_buyers

        rows.append(row)

    if not rows:
        return pd.DataFrame()

    result = pd.DataFrame(rows)
    return result.sort_values("mean_score", ascending=False).reset_index(drop=True)


def compute_controlled_comparison(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    control_var: str = "TOP_TYPE",
    level: str = "nuts2",
    min_count: int = 30,
) -> pd.DataFrame:
    """Vergleicht Regionen bei gleicher Verfahrensart (kontrollierter Vergleich).

    Wenn Bremen hoch scored wegen NOC-Anteil, verschwindet der Unterschied
    bei OPE-only-Vergleich.

    Args:
        scores: DataFrame mit ID_NOTICE_CAN, integrity_index
        meta: DataFrame mit ID_NOTICE_CAN, TAL_LOCATION_NUTS, CAE_TOWN, TOP_TYPE
        control_var: Variable auf die kontrolliert wird (z.B. "TOP_TYPE")
        level: "nuts2" oder "town"
        min_count: Mindestanzahl pro Region + Kontrollgruppe

    Returns:
        DataFrame mit region, control_value, count, mean_score
    """
    merged = scores[["ID_NOTICE_CAN", "integrity_index"]].merge(
        meta[["ID_NOTICE_CAN", "TAL_LOCATION_NUTS", "CAE_TOWN", control_var]],
        on="ID_NOTICE_CAN",
        how="inner",
    )

    if level == "nuts2":
        merged["region"] = merged["TAL_LOCATION_NUTS"].astype(str).str[:3]
    elif level == "town":
        merged["region"] = merged["CAE_TOWN"]
    else:
        raise ValueError(f"Unbekanntes Level: {level}")

    merged = merged[merged["region"].notna() & (merged["region"] != "nan")]

    grouped = (
        merged.groupby(["region", control_var])["integrity_index"]
        .agg(count="count", mean_score="mean")
        .reset_index()
    )
    grouped = grouped.rename(columns={control_var: "control_value"})

    filtered = grouped[grouped["count"] >= min_count]
    return filtered.sort_values(
        ["control_value", "mean_score"], ascending=[True, False]
    ).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Task 3: OPE-Validierung
# ---------------------------------------------------------------------------


def validate_ope_top_n(
    ope_anomalies: pd.DataFrame,
    meta: pd.DataFrame,
    top_n: int = 50,
    min_value_eur: float = 100.0,
) -> pd.DataFrame:
    """Klassifiziert OPE-Anomalien als plausible Auffaelligkeit vs. Datenartefakt.

    Dreistufig: plausible_anomaly / likely_artifact / inconclusive.

    Pruefkriterien:
    1. VALUE_EURO plausibel? (>= min_value_eur)
    2. Exakt runder Wert? (Zehnerpotenz)
    3. Fehlende Pflichtfelder (WIN_NAME, DT_AWARD, NUMBER_OFFERS)
    4. VALUE_EURO vs. CPV-Division-Median (extreme Abweichung)
    5. AWARD_EST_VALUE_EURO vs. VALUE_EURO (implausible Ratio)

    Args:
        ope_anomalies: Output von find_ope_anomalies(), sortiert nach Score
        meta: DataFrame mit VALUE_EURO, AWARD_EST_VALUE_EURO, NUMBER_OFFERS, etc.
        top_n: Anzahl der Top-Faelle
        min_value_eur: Schwellenwert fuer wahrscheinliche Platzhalter

    Returns:
        DataFrame Top-N mit Spalten: classification, artifact_reasons,
        value_vs_cpv_median, est_value_ratio, missing_fields
    """
    if ope_anomalies.empty:
        return ope_anomalies

    top = ope_anomalies.head(top_n).copy()

    # CPV-Division-Median berechnen (aus meta, nicht nur Top-N)
    meta_with_cpv = meta.copy()
    if "CPV" in meta_with_cpv.columns and "VALUE_EURO" in meta_with_cpv.columns:
        meta_with_cpv["cpv_div"] = meta_with_cpv["CPV"].astype(str).str[:5]
        cpv_medians = (
            meta_with_cpv.groupby("cpv_div")["VALUE_EURO"]
            .median()
            .to_dict()
        )
    else:
        cpv_medians = {}

    # Meta-Spalten joinen (falls nicht schon vorhanden)
    join_cols = ["ID_NOTICE_CAN"]
    extra_cols = ["AWARD_EST_VALUE_EURO", "NUMBER_OFFERS", "DT_AWARD", "CPV"]
    for col in extra_cols:
        if col not in top.columns and col in meta.columns:
            join_cols.append(col)
    if len(join_cols) > 1:
        top = top.merge(
            meta[join_cols].drop_duplicates(subset=["ID_NOTICE_CAN"]),
            on="ID_NOTICE_CAN",
            how="left",
        )

    classifications = []
    all_reasons = []
    all_value_ratios = []
    all_est_ratios = []
    all_missing = []

    for _, row in top.iterrows():
        reasons = []
        missing_fields = []

        value = row.get("VALUE_EURO", np.nan)

        # Regel 1: Implausibel niedriger Wert (wahrscheinlicher Platzhalter)
        if pd.notna(value) and value < min_value_eur:
            reasons.append(f"value_below_{int(min_value_eur)}")

        # Regel 2: Exakt runder Wert (Zehnerpotenz >= 1e6)
        if pd.notna(value) and value >= 1e6:
            log_val = np.log10(value)
            if abs(log_val - round(log_val)) < 0.001:
                reasons.append("suspiciously_round_value")

        # Regel 3: Fehlende Kernfelder
        for field in ["WIN_NAME", "DT_AWARD", "NUMBER_OFFERS"]:
            if field in row.index and pd.isna(row[field]):
                missing_fields.append(field)
        if missing_fields:
            reasons.append(f"missing_fields:{','.join(missing_fields)}")

        # Regel 4: VALUE_EURO vs CPV-Median
        cpv_div = str(row.get("CPV", ""))[:5] if pd.notna(row.get("CPV")) else ""
        cpv_median = cpv_medians.get(cpv_div, np.nan)
        if pd.notna(value) and pd.notna(cpv_median) and cpv_median > 0:
            ratio = value / cpv_median
            if ratio < 0.01 or ratio > 100:
                reasons.append("extreme_cpv_ratio")
        else:
            ratio = np.nan
        all_value_ratios.append(ratio)

        # Regel 5: AWARD_EST_VALUE vs VALUE_EURO
        est_value = row.get("AWARD_EST_VALUE_EURO", np.nan)
        if pd.notna(est_value) and pd.notna(value) and value > 0:
            est_ratio = est_value / value
            if est_ratio < 0.1 or est_ratio > 10:
                reasons.append("implausible_est_ratio")
        else:
            est_ratio = np.nan
        all_est_ratios.append(est_ratio)

        # Klassifikation
        if len(reasons) >= 2:
            classification = "likely_artifact"
        elif len(reasons) == 0:
            classification = "plausible_anomaly"
        else:
            classification = "inconclusive"

        classifications.append(classification)
        all_reasons.append(reasons)
        all_missing.append(missing_fields)

    top["classification"] = classifications
    top["artifact_reasons"] = all_reasons
    top["value_vs_cpv_median"] = all_value_ratios
    top["est_value_ratio"] = all_est_ratios
    top["missing_fields_list"] = all_missing

    return top.reset_index(drop=True)


# ---------------------------------------------------------------------------
# Task 5: Zusatzanalysen
# ---------------------------------------------------------------------------


def detect_buyer_score_shifts(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    min_tenders: int = 10,
) -> pd.DataFrame:
    """Findet Buyer mit abrupten Score-Spruengen zwischen Halbjahren.

    Vergleicht Mean-Score pro Buyer in aufeinanderfolgenden Halbjahres-Kohorten.
    Grosser Anstieg = moeglicher Regime-Wechsel (neue Vergabepraxis).

    Args:
        scores: DataFrame mit ID_NOTICE_CAN, integrity_index, is_covid (optional)
        meta: DataFrame mit ID_NOTICE_CAN, CAE_NAME, DT_DISPATCH
        min_tenders: Mindestanzahl Vergaben pro Buyer insgesamt

    Returns:
        DataFrame mit CAE_NAME, period_before, period_after,
        mean_before, mean_after, delta, n_before, n_after, is_covid_shift
    """
    merged = scores[["ID_NOTICE_CAN", "integrity_index"]].merge(
        meta[["ID_NOTICE_CAN", "CAE_NAME", "DT_DISPATCH"]],
        on="ID_NOTICE_CAN",
        how="inner",
    )

    # Halbjahres-Kohorte berechnen
    merged["dt_parsed"] = pd.to_datetime(
        merged["DT_DISPATCH"], format="%d/%m/%y", errors="coerce"
    )
    merged = merged.dropna(subset=["dt_parsed"])
    merged["half_year"] = (
        merged["dt_parsed"].dt.year.astype(str)
        + "-H"
        + np.where(merged["dt_parsed"].dt.month <= 6, "1", "2")
    )

    # COVID-Perioden (2020-H1 bis 2021-H2)
    covid_periods = {"2020-H1", "2020-H2", "2021-H1", "2021-H2"}

    rows = []
    for buyer, group in merged.groupby("CAE_NAME"):
        if len(group) < min_tenders:
            continue

        # Mean-Score pro Halbjahr
        period_scores = (
            group.groupby("half_year")["integrity_index"]
            .agg(mean_score="mean", count="count")
            .reset_index()
            .sort_values("half_year")
        )

        if len(period_scores) < 2:
            continue

        # Groessten absoluten Sprung finden
        max_delta = 0.0
        best_row = None
        for i in range(1, len(period_scores)):
            prev = period_scores.iloc[i - 1]
            curr = period_scores.iloc[i]
            delta = curr["mean_score"] - prev["mean_score"]

            if abs(delta) > abs(max_delta):
                max_delta = delta
                best_row = {
                    "CAE_NAME": buyer,
                    "period_before": prev["half_year"],
                    "period_after": curr["half_year"],
                    "mean_before": prev["mean_score"],
                    "mean_after": curr["mean_score"],
                    "delta": delta,
                    "n_before": int(prev["count"]),
                    "n_after": int(curr["count"]),
                    "is_covid_shift": (
                        prev["half_year"] in covid_periods
                        or curr["half_year"] in covid_periods
                    ),
                }

        if best_row:
            rows.append(best_row)

    if not rows:
        return pd.DataFrame(columns=[
            "CAE_NAME", "period_before", "period_after",
            "mean_before", "mean_after", "delta",
            "n_before", "n_after", "is_covid_shift",
        ])

    result = pd.DataFrame(rows)
    return result.sort_values("delta", key=abs, ascending=False).reset_index(drop=True)


def compute_buyer_hhi(
    meta: pd.DataFrame,
    min_awards: int = 5,
    min_value_eur: float = 0.0,
) -> pd.DataFrame:
    """Berechnet Herfindahl-Hirschman-Index pro Buyer (Supplier-Konzentration).

    HHI = Sum(share_i^2) wobei share_i = Anteil Supplier i am Gesamtvolumen.
    HHI = 1.0 = nur 1 Supplier (Monopol)
    HHI nahe 0 = viele Supplier mit gleichem Anteil (Wettbewerb)

    Args:
        meta: DataFrame mit CAE_NAME, WIN_NAME, VALUE_EURO
        min_awards: Mindestanzahl Vergaben pro Buyer
        min_value_eur: Mindestwert fuer VALUE_EURO (Platzhalter-Filter)

    Returns:
        DataFrame mit CAE_NAME, hhi, n_awards, n_suppliers,
        top_supplier, top_supplier_share — sortiert nach HHI absteigend
    """
    required = {"CAE_NAME", "WIN_NAME", "VALUE_EURO"}
    if not required.issubset(meta.columns):
        raise ValueError(f"Fehlende Spalten: {required - set(meta.columns)}")

    # Nur Records mit gueltigem Wert (+ Platzhalter-Filter)
    valid = meta[meta["VALUE_EURO"].notna() & (meta["VALUE_EURO"] > 0)].copy()
    if min_value_eur > 0:
        valid = valid[valid["VALUE_EURO"] >= min_value_eur]

    rows = []
    for buyer, group in valid.groupby("CAE_NAME"):
        if len(group) < min_awards:
            continue

        # Volumen pro Supplier
        supplier_volumes = group.groupby("WIN_NAME")["VALUE_EURO"].sum()
        total_volume = supplier_volumes.sum()

        if total_volume <= 0:
            continue

        shares = supplier_volumes / total_volume
        hhi = float((shares**2).sum())

        top_supplier = supplier_volumes.idxmax()
        top_share = float(shares.max())

        rows.append({
            "CAE_NAME": buyer,
            "hhi": round(hhi, 4),
            "n_awards": len(group),
            "n_suppliers": len(supplier_volumes),
            "top_supplier": top_supplier,
            "top_supplier_share": round(top_share, 4),
        })

    if not rows:
        return pd.DataFrame(columns=[
            "CAE_NAME", "hhi", "n_awards", "n_suppliers",
            "top_supplier", "top_supplier_share",
        ])

    result = pd.DataFrame(rows)
    return result.sort_values("hhi", ascending=False).reset_index(drop=True)
