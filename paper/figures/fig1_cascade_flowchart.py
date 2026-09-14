"""Figure F1: Three pathways by which placeholder values enter the analysis.

Konzept-Diagramm (keine Daten-Aggregation). Version 2 (R2, 2026-09-14): ersetzt den
Einzelpfad "ind_5 → NaN → Composite → 92 % = artifacts / 42 % CEM", der (a) den v1.2-Filter
mit dem ungefilterten v1.1-Befund verband, (b) "= artifacts" ueberclaimte und (c) die CEM-
Sensitivitaet faelschlich aus dem Composite ableitete (Wert ist dort Matching-Kovariate).
Drei getrennte Pfade: unfiltered scoring (v1.1) / filtered scoring (v1.2) / value-matched CEM.
Version 2.1 (Runde 3, 2026-09-14): Druckgroesse (8 in breit, 9-pt-Schrift, Einbettung 160 mm).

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
    """Create Figure F1: three pathways (v1.1 scoring, v1.2 scoring, CEM confounder analysis).

    v2.1 (Runde 3, 2026-09-14): Druckgroesse. Die Figur ist 8 in breit und wird mit 160 mm
    (6.3 in) eingebettet, Skalierung 0.79 -> Box-Schrift 9 pt erscheint mit ~7.1 pt (vorher
    12 in / 150 mm = 0.49 -> ~4.2 pt). Zeilen sind auf <= 31 Zeichen umbrochen.
    """
    fig, ax = plt.subplots(figsize=(8.0, 7.4))
    ax.set_xlim(0, 8.0)
    ax.set_ylim(0, 7.4)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    c_source = "#D32F2F"  # red — data quality failure
    c_direct = "#F57C00"  # orange — effect on an indicator or covariate
    c_stage = "#1976D2"  # blue — effect on composite or matching
    c_result = "#616161"  # gray — downstream impact
    fs_box = 9.0
    fs_head = 9.0
    fs_legend = 8.5

    def draw_box(x, y, w, h, text, color, fontsize=fs_box):
        box = mpatches.FancyBboxPatch(
            (x - w / 2, y - h / 2),
            w,
            h,
            boxstyle="round,pad=0.08",
            facecolor=color,
            edgecolor="black",
            linewidth=0.9,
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
            linespacing=1.25,
        )

    def draw_arrow(x1, y1, x2, y2):
        ax.annotate(
            "",
            xy=(x2, y2),
            xytext=(x1, y1),
            arrowprops={"arrowstyle": "->", "lw": 1.2, "color": "#333"},
        )

    # Source
    draw_box(
        4.0,
        6.8,
        5.6,
        0.9,
        "Placeholder contract values\n(VALUE_EURO < 100 EUR)\n"
        "13.8% of all lot records (16.5% of valued)",
        c_source,
        9.5,
    )

    cols = {"A": 1.33, "B": 4.0, "C": 6.67}
    headers = {
        "A": "Pathway A\nunfiltered scoring (v1.1)",
        "B": "Pathway B\nfiltered scoring (v1.2)",
        "C": "Pathway C\nconfounder analysis (CEM)",
    }
    # Bus line from the source to the three pathways (no diagonal arrows across labels)
    ax.plot([4.0, 4.0], [6.35, 6.15], color="#333", lw=1.2)
    ax.plot([cols["A"], cols["C"]], [6.15, 6.15], color="#333", lw=1.2)
    for k, x in cols.items():
        draw_arrow(x, 6.15, x, 5.45)
        ax.text(
            x,
            5.82,
            headers[k],
            ha="center",
            va="center",
            fontsize=fs_head,
            style="italic",
            zorder=5,
            linespacing=1.2,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5},
        )

    bw = 2.4
    # Level 2: effect on indicator / covariate
    y2, h2 = 4.9, 1.05
    draw_box(
        cols["A"],
        y2,
        bw,
        h2,
        "ind_5 = standardized\nlog value → extreme\nscore by construction",
        c_direct,
    )
    draw_box(
        cols["B"],
        y2,
        bw,
        h2,
        "ind_5 → NaN (not comparable)\nind_6 → 0 (excluded by the\nplaceholder filter)",
        c_direct,
    )
    draw_box(
        cols["C"],
        y2,
        bw,
        h2,
        "Log value (quartiles) is a\nmatching covariate; all\nplaceholders in the\n"
        "lowest value quartile",
        c_direct,
    )
    # Level 3: effect on composite / matching
    y3, h3 = 3.45, 1.0
    draw_box(
        cols["A"],
        y3,
        bw,
        h3,
        "Composite rank inflated\nthrough the value channel",
        c_stage,
    )
    draw_box(
        cols["B"],
        y3,
        bw,
        h3,
        "Composite uses\navailable indicators only;\ncoverage and effective\nweights vary",
        c_stage,
    )
    draw_box(
        cols["C"],
        y3,
        bw,
        h3,
        "Strata re-cut when\nplaceholder records\nare excluded",
        c_stage,
    )
    # Level 4: downstream impact
    y4, h4 = 1.95, 1.2
    draw_box(
        cols["A"],
        y4,
        bw,
        h4,
        "46 of the open-procedure top 50\ncarry placeholders;\n5 of the 46 remain in the\n"
        "value-free top 50 (§4.6)",
        c_result,
    )
    draw_box(
        cols["B"],
        y4,
        bw,
        h4,
        "Placeholder notices in the\nopen-procedure top 50:\n46/50 before filtering →\n"
        "0/50 after filtering (Table 9)",
        c_result,
    )
    draw_box(
        cols["C"],
        y4,
        bw,
        h4,
        "CEM-ATE −0.446 → −0.260 bids\n(42% shift; composition and\nre-stratification\n"
        "combined, Table 7)",
        c_result,
    )
    for x in cols.values():
        draw_arrow(x, y2 - h2 / 2, x, y3 + h3 / 2)
        draw_arrow(x, y3 - h3 / 2, x, y4 + h4 / 2)

    legend_elements = [
        mpatches.Patch(facecolor=c_source, label="Data quality failure"),
        mpatches.Patch(facecolor=c_direct, label="Effect on indicator or covariate"),
        mpatches.Patch(facecolor=c_stage, label="Effect on composite or matching"),
        mpatches.Patch(facecolor=c_result, label="Downstream impact"),
    ]
    ax.legend(
        handles=legend_elements,
        loc="lower center",
        ncol=2,
        fontsize=fs_legend,
        frameon=False,
        bbox_to_anchor=(0.5, 0.0),
    )

    plt.tight_layout()
    plt.savefig("paper/figures/fig1_cascade_flowchart.png", dpi=300, bbox_inches="tight")
    plt.savefig("paper/figures/fig1_cascade_flowchart.pdf", bbox_inches="tight")
    plt.close()
    print("F1 saved: paper/figures/fig1_cascade_flowchart.png")


if __name__ == "__main__":
    run_self_check()
    create_cascade_flowchart()
