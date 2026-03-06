"""Abbildung F2: Laendervergleich — PH-Rate DE vs FR/IT/ES (Vollpopulation)."""

import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 11,
    "axes.linewidth": 0.8,
    "figure.dpi": 300,
})


def create_country_comparison():
    """Erstellt Laendervergleich Bar-Plot mit Vollpopulationsdaten."""
    countries = ["Germany", "France", "Spain", "Italy"]
    ph_rates = [13.84, 2.29, 6.48, 0.93]
    n_total = [115_494, 149_228, 8_182, 9_096]

    # Wilson 95% CIs
    ci_lower = [13.64, 2.22, 5.96, 0.76]
    ci_upper = [14.04, 2.37, 7.03, 1.15]

    yerr_lower = [r - cl for r, cl in zip(ph_rates, ci_lower)]
    yerr_upper = [cu - r for r, cu in zip(ph_rates, ci_upper)]

    # Farbcodierung: DE rot, andere abgestuft
    colors = ["#D32F2F", "#FFA726", "#FF7043", "#4CAF50"]

    fig, ax = plt.subplots(figsize=(7, 4.5))

    bars = ax.bar(countries, ph_rates, color=colors, width=0.6,
                  edgecolor="black", linewidth=0.5, alpha=0.85, zorder=3)
    ax.errorbar(countries, ph_rates, yerr=[yerr_lower, yerr_upper],
                fmt="none", ecolor="black", capsize=5, capthick=1.2,
                linewidth=1.2, zorder=4)

    ax.set_ylabel("Placeholder rate (%)", fontsize=12)
    ax.set_title(
        "Placeholder prevalence in CPV 45 (construction)\n"
        "by EU member state — population-level analysis",
        fontsize=12, fontweight="bold", pad=12,
    )

    # Annotationen
    for i, (rate, n) in enumerate(zip(ph_rates, n_total)):
        ax.text(i, rate + yerr_upper[i] + 0.5,
                f"{rate:.1f}%\n(N = {n:,})",
                ha="center", fontsize=8, fontweight="bold")

    ax.set_ylim(0, 20)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.3, linestyle="--")

    # Hinweis auf Faktor
    ax.annotate("6\u00d7", xy=(0.5, 8), fontsize=14, fontweight="bold",
                color="#666", ha="center")
    ax.annotate("15\u00d7", xy=(2.5, 4), fontsize=14, fontweight="bold",
                color="#666", ha="center")

    plt.tight_layout()
    plt.savefig("paper/figures/fig2_country_comparison.png", dpi=300,
                bbox_inches="tight")
    plt.savefig("paper/figures/fig2_country_comparison.pdf",
                bbox_inches="tight")
    plt.close()
    print("F2 gespeichert: paper/figures/fig2_country_comparison.png")


if __name__ == "__main__":
    create_country_comparison()
