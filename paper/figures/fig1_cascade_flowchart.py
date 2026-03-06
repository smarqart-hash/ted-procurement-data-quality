"""Abbildung F1: Kaskaden-Flowchart — VALUE_EURO < 100 kontaminiert Scoring-System."""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# Akademischer Stil: weisser Hintergrund, keine Farb-Exzesse
plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.linewidth": 0.8,
    "figure.dpi": 300,
})


def create_cascade_flowchart():
    """Erstellt Kaskaden-Flowchart als Abbildung F1."""
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")

    # Farben
    c_source = "#D32F2F"  # Rot — Problem-Quelle
    c_direct = "#F57C00"  # Orange — direkte Wirkung
    c_indirect = "#1976D2"  # Blau — indirekte Wirkung
    c_result = "#616161"  # Grau — Ergebnis
    c_bg = "#FAFAFA"

    fig.patch.set_facecolor("white")

    # Box-Funktion
    def draw_box(x, y, w, h, text, color, fontsize=9):
        box = mpatches.FancyBboxPatch(
            (x - w / 2, y - h / 2), w, h,
            boxstyle="round,pad=0.15",
            facecolor=color, edgecolor="black", linewidth=1.0, alpha=0.9,
        )
        ax.add_patch(box)
        ax.text(x, y, text, ha="center", va="center", fontsize=fontsize,
                fontweight="bold", color="white", wrap=True)

    # Pfeil-Funktion
    def draw_arrow(x1, y1, x2, y2):
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops={"arrowstyle": "->", "lw": 1.5, "color": "#333"},
        )

    # Ebene 1: Quelle
    draw_box(5.0, 5.2, 3.5, 0.7, "VALUE_EURO < 100 EUR\n16.5% of records", c_source, 10)

    # Ebene 2: Direkte Effekte
    draw_box(2.5, 3.6, 2.8, 0.65, "Ind 5 (Price Anomaly)\n→ NaN", c_direct, 9)
    draw_box(7.5, 3.6, 2.8, 0.65, "Ind 6 (Splitting)\n→ Score = 0", c_direct, 9)

    # Ebene 3: Indirekter Effekt
    draw_box(5.0, 2.2, 3.5, 0.65, "Composite Score\nverzerrte Gewichtung", c_indirect, 9)

    # Ebene 4: Ergebnis
    draw_box(2.5, 0.8, 2.8, 0.65, "92% Anomalien\n= Artefakte", c_result, 9)
    draw_box(7.5, 0.8, 2.8, 0.65, "H4 ATE ±42%\nEffektgroeße instabil", c_result, 9)

    # Pfeile
    draw_arrow(4.0, 4.85, 2.8, 3.95)
    draw_arrow(6.0, 4.85, 7.2, 3.95)
    draw_arrow(2.5, 3.25, 4.2, 2.55)
    draw_arrow(7.5, 3.25, 5.8, 2.55)
    draw_arrow(4.2, 1.85, 2.8, 1.15)
    draw_arrow(5.8, 1.85, 7.2, 1.15)

    # Legende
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
    print("F1 gespeichert: paper/figures/fig1_cascade_flowchart.png")


if __name__ == "__main__":
    create_cascade_flowchart()
