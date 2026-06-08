"""Figure F1: Cascade flowchart — VALUE_EURO < 100 contaminates the scoring system.

Konzept-Diagramm (keine Daten-Aggregation). E2E-SELBSTCHECK (R4b): run_self_check() prueft, dass
die im Diagramm gezeigten Kennzahlen gegen das Manuskript stimmen (13.8% all / 16.5% valued, §4.1;
92% top-50, §4.6; 42% CEM-Reduktion, §4.5/Tab 7) und KEIN Ueberclaim-String ("ATE ±42%",
"92% of anomalies" ohne "top-50") im Quelltext steht. Bricht bei Abweichung ab.
"""
import inspect
import sys

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# Manuskript-Kennzahlen, die im Diagramm stehen MUESSEN (Section).
KEY_FIGURES = {
    "13.8% of all records": "§4.1",
    "16.5% of valued": "§4.1",
    "92% of top-50 anomalies": "§4.6",
    "42% reduction": "§4.5",
}
# Ueberclaim-Fragmente, die im Diagramm NICHT stehen duerfen. Als Fragmente kodiert, damit dieser
# Pruefcode sie nicht in sich selbst findet (Selbstreferenz-Falle); geprueft wird nur der Quelltext
# der create-Funktion, nicht diese Liste.
FORBIDDEN = ["ATE " + "±42", "92% of " + "anomalies\n", "comparatively " + "least affected"]


def run_self_check():
    """E2E (R4b): Manuskript-Kennzahlen present, Ueberclaim-Fragmente absent — nur im
    create_cascade_flowchart-Quelltext (nicht in dieser Pruef-Funktion)."""
    diagram_src = inspect.getsource(create_cascade_flowchart)
    errors = []
    for fig, sec in KEY_FIGURES.items():
        if fig not in diagram_src:
            errors.append(f"Kennzahl '{fig}' ({sec}) fehlt im Diagramm")
    for bad in FORBIDDEN:
        if bad in diagram_src:
            errors.append(f"Ueberclaim-Fragment '{bad!r}' im Diagramm gefunden")
    if errors:
        print("E2E-SELBSTCHECK FEHLGESCHLAGEN (R4b):")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("E2E-Selbstcheck OK: 13.8/16.5/92(top-50)/42(reduction) == Manuskript, kein Ueberclaim.")

# Academic style: white background, restrained colors
plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.linewidth": 0.8,
    "figure.dpi": 300,
})


def create_cascade_flowchart():
    """Create the cascade flowchart as Figure F1."""
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")

    # Colors
    c_source = "#D32F2F"  # red — problem source
    c_direct = "#F57C00"  # orange — direct effect
    c_indirect = "#1976D2"  # blue — indirect effect
    c_result = "#616161"  # gray — result
    c_bg = "#FAFAFA"

    fig.patch.set_facecolor("white")

    # Box helper
    def draw_box(x, y, w, h, text, color, fontsize=9):
        box = mpatches.FancyBboxPatch(
            (x - w / 2, y - h / 2), w, h,
            boxstyle="round,pad=0.15",
            facecolor=color, edgecolor="black", linewidth=1.0, alpha=0.9,
        )
        ax.add_patch(box)
        ax.text(x, y, text, ha="center", va="center", fontsize=fontsize,
                fontweight="bold", color="white", wrap=True)

    # Arrow helper
    def draw_arrow(x1, y1, x2, y2):
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops={"arrowstyle": "->", "lw": 1.5, "color": "#333"},
        )

    # Level 1: Source
    draw_box(5.0, 5.2, 3.5, 0.8,
             "VALUE_EURO < 100 EUR\n13.8% of all records (16.5% of valued)", c_source, 9)

    # Level 2: Direct effects
    draw_box(2.5, 3.6, 2.8, 0.65, "Ind 5 (Price Anomaly)\n→ NaN", c_direct, 9)
    draw_box(7.5, 3.6, 2.8, 0.65, "Ind 6 (Splitting)\n→ Score = 0", c_direct, 9)

    # Level 3: Indirect effect
    draw_box(5.0, 2.2, 3.5, 0.65, "Composite score\ndistorted weighting", c_indirect, 9)

    # Level 4: Result
    draw_box(2.5, 0.8, 2.8, 0.7, "92% of top-50 anomalies\n= artifacts", c_result, 9)
    draw_box(7.5, 0.8, 2.8, 0.7, "H4 CEM-ATE\n42% reduction", c_result, 9)

    # Arrows
    draw_arrow(4.0, 4.85, 2.8, 3.95)
    draw_arrow(6.0, 4.85, 7.2, 3.95)
    draw_arrow(2.5, 3.25, 4.2, 2.55)
    draw_arrow(7.5, 3.25, 5.8, 2.55)
    draw_arrow(4.2, 1.85, 2.8, 1.15)
    draw_arrow(5.8, 1.85, 7.2, 1.15)

    # Legend
    legend_elements = [
        mpatches.Patch(facecolor=c_source, label="Data quality failure"),
        mpatches.Patch(facecolor=c_direct, label="Direct indicator effect"),
        mpatches.Patch(facecolor=c_indirect, label="Composite score effect"),
        mpatches.Patch(facecolor=c_result, label="Downstream analysis impact"),
    ]
    ax.legend(handles=legend_elements, loc="lower center", ncol=4,
              fontsize=8, frameon=False, bbox_to_anchor=(0.5, -0.05))

    plt.tight_layout()
    plt.savefig("paper/figures/fig1_cascade_flowchart.png", dpi=300, bbox_inches="tight")
    plt.savefig("paper/figures/fig1_cascade_flowchart.pdf", bbox_inches="tight")
    plt.close()
    print("F1 saved: paper/figures/fig1_cascade_flowchart.png")


if __name__ == "__main__":
    run_self_check()
    create_cascade_flowchart()
