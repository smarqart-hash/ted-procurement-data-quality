"""Figure F1: Three pathways by which placeholder values enter the analysis.

Konzept-Diagramm (keine Daten-Aggregation). Version 2 (R2, 2026-09-14): ersetzt den
Einzelpfad "ind_5 → NaN → Composite → 92 % = artifacts / 42 % CEM", der (a) den v1.2-Filter
mit dem ungefilterten v1.1-Befund verband, (b) "= artifacts" ueberclaimte und (c) die CEM-
Sensitivitaet faelschlich aus dem Composite ableitete (Wert ist dort Matching-Kovariate).
Drei getrennte Pfade: unfiltered scoring (v1.1) / filtered scoring (v1.2) / value-matched CEM.

E2E-SELBSTCHECK (R4b): run_self_check() prueft, dass jede Kennzahl im Diagramm woertlich im
Manuskript (paper/draft.md) steht und KEIN Ueberclaim-Fragment im Diagramm-Quelltext vorkommt.
Bricht bei Abweichung ab.
"""

import inspect
import sys
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
DRAFT = ROOT / "paper" / "draft.md"

# Kennzahl im Diagramm -> Fragment, das woertlich im Manuskript stehen muss (Section).
KEY_FIGURES = {
    "13.8% of all lot records": ("13.8% of all records", "§4.1"),
    "16.5% of valued": ("16.5% of the 96,838 records with non-null", "§4.1"),
    "46 of the open-procedure top 50": ("46 of the 50 top-scoring records", "§1/§4.6"),
    "5 of the 46 remain": ("5 of the 46 placeholder records in the top 50", "§4.6"),
    "available indicators only": ("computed from fewer indicators", "§4.5"),
    "46/50 before filtering": ("46 → 0", "Table 9"),
    "0/50 after filtering": ("0 of these 50 records remain placeholders", "Table 9"),
    "bids": ("ATE in number of bids received", "Table 7"),
    "lowest value quartile": ("lowest value quartile", "§4.5"),
    "−0.446": ("−0.446", "§4.5/Tab 7"),
    "−0.260": ("−0.260", "§4.5/Tab 7"),
    "42%": ("42% reduction", "§4.5/Tab 7"),
}
# Ueberclaim-Fragmente, die im Diagramm NICHT stehen duerfen (als Fragmente kodiert, damit die
# Pruefung sich nicht selbst findet).
FORBIDDEN = ["= " + "artifacts", "92% of " + "anomalies", "owed " + "their rank", "ATE " + "±42"]


def run_self_check() -> None:
    """E2E (R4b): jede Diagramm-Kennzahl steht im Manuskript; kein Ueberclaim im Diagramm."""
    diagram_src = inspect.getsource(create_cascade_flowchart)
    draft = DRAFT.read_text(encoding="utf-8")
    errors = []
    for shown, (needle, sec) in KEY_FIGURES.items():
        if shown not in diagram_src:
            errors.append(f"Kennzahl '{shown}' ({sec}) fehlt im Diagramm")
        if needle not in draft:
            errors.append(f"Manuskript-Fragment '{needle}' ({sec}) fehlt in draft.md")
    for bad in FORBIDDEN:
        if bad in diagram_src:
            errors.append(f"Ueberclaim-Fragment {bad!r} im Diagramm gefunden")
    if errors:
        print("E2E-SELBSTCHECK FEHLGESCHLAGEN (R4b):")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print(f"E2E-Selbstcheck OK: {len(KEY_FIGURES)} Kennzahlen == Manuskript, kein Ueberclaim.")


plt.rcParams.update(
    {"font.family": "serif", "font.size": 10, "axes.linewidth": 0.8, "figure.dpi": 300}
)


def create_cascade_flowchart() -> None:
    """Create Figure F1: three pathways (v1.1 scoring, v1.2 scoring, CEM confounder analysis)."""
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    c_source = "#D32F2F"  # red — data quality failure
    c_direct = "#F57C00"  # orange — effect on an indicator or covariate
    c_stage = "#1976D2"  # blue — effect on composite or matching
    c_result = "#616161"  # gray — downstream impact

    def draw_box(x, y, w, h, text, color, fontsize=8.5):
        box = mpatches.FancyBboxPatch(
            (x - w / 2, y - h / 2),
            w,
            h,
            boxstyle="round,pad=0.12",
            facecolor=color,
            edgecolor="black",
            linewidth=1.0,
            alpha=0.92,
        )
        ax.add_patch(box)
        ax.text(
            x,
            y,
            text,
            ha="center",
            va="center",
            fontsize=fontsize,
            fontweight="bold",
            color="white",
        )

    def draw_arrow(x1, y1, x2, y2):
        ax.annotate(
            "",
            xy=(x2, y2),
            xytext=(x1, y1),
            arrowprops={"arrowstyle": "->", "lw": 1.4, "color": "#333"},
        )

    # Source
    draw_box(
        6.0,
        6.2,
        5.0,
        0.8,
        "Placeholder contract values (VALUE_EURO < 100 EUR)\n"
        "13.8% of all lot records (16.5% of valued)",
        c_source,
        9,
    )

    cols = {"A": 2.0, "B": 6.0, "C": 10.0}
    headers = {
        "A": "Pathway A — unfiltered scoring (v1.1)",
        "B": "Pathway B — filtered scoring (v1.2)",
        "C": "Pathway C — confounder analysis (CEM)",
    }
    # Bus line from the source to the three pathways (no diagonal arrows across labels)
    ax.plot([6.0, 6.0], [5.8, 5.55], color="#333", lw=1.4)
    ax.plot([cols["A"], cols["C"]], [5.55, 5.55], color="#333", lw=1.4)
    for k, x in cols.items():
        draw_arrow(x, 5.55, x, 4.78)
        ax.text(
            x,
            5.15,
            headers[k],
            ha="center",
            va="center",
            fontsize=8.5,
            style="italic",
            zorder=5,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 2.0},
        )

    bw, bh = 3.4, 0.9
    # Level 2: effect on indicator / covariate
    draw_box(
        cols["A"],
        4.3,
        bw,
        bh,
        "ind_5 = standardized log value\n→ extreme score by construction",
        c_direct,
    )
    draw_box(
        cols["B"],
        4.3,
        bw,
        bh,
        "ind_5 → NaN (not comparable)\nind_6 → 0 (excluded by the placeholder filter)",
        c_direct,
    )
    draw_box(
        cols["C"],
        4.3,
        bw,
        bh,
        "Log value (quartiles) is a matching\ncovariate; all placeholders in the\n"
        "lowest value quartile",
        c_direct,
    )
    # Level 3: effect on composite / matching
    draw_box(
        cols["A"],
        2.9,
        bw,
        bh,
        "Composite rank inflated\nthrough the value channel",
        c_stage,
    )
    draw_box(
        cols["B"],
        2.9,
        bw,
        bh,
        "Composite uses available indicators only;\ncoverage and effective weights vary",
        c_stage,
    )
    draw_box(
        cols["C"],
        2.9,
        bw,
        bh,
        "Strata re-cut when placeholder\nrecords are excluded",
        c_stage,
    )
    # Level 4: downstream impact
    draw_box(
        cols["A"],
        1.4,
        bw,
        1.0,
        "46 of the open-procedure top 50 carry\nplaceholders; 5 of the 46 remain\n"
        "in the value-free top 50 (§4.6)",
        c_result,
    )
    draw_box(
        cols["B"],
        1.4,
        bw,
        1.0,
        "Placeholder notices in the open-procedure\ntop 50: 46/50 before filtering →\n"
        "0/50 after filtering (Table 9)",
        c_result,
    )
    draw_box(
        cols["C"],
        1.4,
        bw,
        1.0,
        "CEM-ATE −0.446 → −0.260 bids\n(42% shift; composition and\n"
        "re-stratification combined, Table 7)",
        c_result,
    )
    for x in cols.values():
        draw_arrow(x, 3.85, x, 3.35)
        draw_arrow(x, 2.45, x, 1.9)

    legend_elements = [
        mpatches.Patch(facecolor=c_source, label="Data quality failure"),
        mpatches.Patch(facecolor=c_direct, label="Effect on indicator or covariate"),
        mpatches.Patch(facecolor=c_stage, label="Effect on composite or matching"),
        mpatches.Patch(facecolor=c_result, label="Downstream impact"),
    ]
    ax.legend(
        handles=legend_elements,
        loc="lower center",
        ncol=4,
        fontsize=8,
        frameon=False,
        bbox_to_anchor=(0.5, -0.04),
    )

    plt.tight_layout()
    plt.savefig("paper/figures/fig1_cascade_flowchart.png", dpi=300, bbox_inches="tight")
    plt.savefig("paper/figures/fig1_cascade_flowchart.pdf", bbox_inches="tight")
    plt.close()
    print("F1 saved: paper/figures/fig1_cascade_flowchart.png")


if __name__ == "__main__":
    run_self_check()
    create_cascade_flowchart()
