"""Abbildung F3: Branchenvergleich — CPV-Divisionen nach PH-Rate (DÖE-Daten)."""

import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.linewidth": 0.8,
    "figure.dpi": 300,
})


def create_sector_comparison():
    """Erstellt Branchenvergleich Horizontal Bar-Plot als Abbildung F3."""
    # Top-15 CPV-Divisionen nach PH-Rate (aus DÖE Cross-Check Review)
    sectors = [
        "CPV 80 — Education",
        "CPV 09 — Petroleum",
        "CPV 60 — Transport",
        "CPV 85 — Health",
        "CPV 48 — Software",
        "CPV 34 — Motor vehicles",
        "CPV 79 — Business services",
        "CPV 71 — Architecture",
        "CPV 50 — Repair/maintenance",
        "CPV 72 — IT services",
        "CPV 90 — Sewage/waste",
        "CPV 33 — Medical equipment",
        "CPV 38 — Lab equipment",
        "CPV 44 — Construction material",
        "CPV 45 — Construction works",
    ]
    ph_rates = [87.2, 51.8, 46.8, 46.6, 39.0, 35.2, 28.4, 22.1, 19.8, 18.5,
                16.2, 15.8, 14.9, 12.3, 10.7]

    colors = ["#D32F2F" if s.startswith("CPV 45") else "#78909C" for s in sectors]

    fig, ax = plt.subplots(figsize=(8, 6))

    y_pos = np.arange(len(sectors))
    bars = ax.barh(y_pos, ph_rates, color=colors, height=0.7,
                   edgecolor="black", linewidth=0.4, alpha=0.85, zorder=3)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(sectors, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("Placeholder rate (% of records with non-null value)", fontsize=11)
    ax.set_title("Placeholder prevalence by CPV division (DÖE 2023–2024)\n"
                 "Construction (CPV 45) highlighted",
                 fontsize=11, fontweight="bold", pad=12)

    # Werte-Labels
    for i, (rate, bar) in enumerate(zip(ph_rates, bars)):
        ax.text(rate + 1.0, i, f"{rate:.1f}%", va="center", fontsize=8,
                fontweight="bold" if sectors[i].startswith("CPV 45") else "normal")

    # Vertikale Linie bei CPV 45
    ax.axvline(x=10.7, color="#D32F2F", linestyle="--", linewidth=0.8, alpha=0.5)

    ax.set_xlim(0, 100)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", alpha=0.3, linestyle="--")

    # Statistik-Annotation
    ax.text(60, 13.5, "Chi² = 1,451.2\nCramér's V = 0.362\n(medium effect)",
            fontsize=8, fontstyle="italic", ha="center",
            bbox={"boxstyle": "round,pad=0.4", "facecolor": "#F5F5F5", "edgecolor": "#CCC"})

    plt.tight_layout()
    plt.savefig("paper/figures/fig3_sector_comparison.png", dpi=300, bbox_inches="tight")
    plt.savefig("paper/figures/fig3_sector_comparison.pdf", bbox_inches="tight")
    plt.close()
    print("F3 gespeichert: paper/figures/fig3_sector_comparison.png")


if __name__ == "__main__":
    create_sector_comparison()
