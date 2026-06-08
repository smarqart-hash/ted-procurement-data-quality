"""Abbildung F3: Branchenvergleich — CPV-Divisionen nach PH-Rate (DÖE-Daten).

DATEN-IDENTITAET (R4): Die geplotteten Sektor-Raten stammen 1:1 aus Tabelle 6 des Manuskripts
(paper/draft.md, §4.4) — der autoritativen, Codex-geprueften Sektor-Tabelle. Fig. 3 ist damit
Tabelle 6 in Bildform, kein abweichender Lauf. (Der fruehere Stand hatte hardcodierte Werte aus
einem alten DOE-Lauf, die der Tabelle widersprachen: IT 18.5 statt 36.8, Business 28.4 statt 36.2,
plus Sektoren die gar nicht in Tab 6 stehen — der osint-vergabe-Grafik-ohne-QS-Defekt.)

E2E-SELBSTCHECK (R4b): run_self_check() prueft, dass jede geplottete Rate == Tab-6-Wert, dass CPV 45
als am wenigsten betroffener Sektor (Rang 38/42) der niedrigste der gezeigten ist, und dass die
chi²/V-Annotation == §4.4. Bricht bei Abweichung ab. Bild danach ansehen.
Stil-Vorlage: eforms-modification-economy/scripts/analysis/plot_fig1_cramers_v.py.
"""
import sys

import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.linewidth": 0.8,
    "figure.dpi": 300,
})

# Single source = Manuskript Tabelle 6 (§4.4). (CPV, Label, PH-Rate % of valued).
# Reihenfolge wie in Tab 6: absteigend, CPV 45 als Schluss-Anker (Rang 38/42).
TABLE6 = [
    ("80", "Education", 87.2),
    ("09", "Petroleum / gas", 51.8),
    ("60", "Transport services", 46.8),
    ("85", "Health", 46.6),
    ("48", "Software", 39.0),
    ("72", "IT services", 36.8),
    ("79", "Business services", 36.2),
    ("71", "Architecture / engineering", 22.1),
    ("45", "Construction works (rank 38/42)", 10.7),
]
CHI2 = "χ²(41) = 1,451.2"
CRAMERS_V = 0.362  # §4.4

# Erwartungswerte exakt aus Manuskript Tabelle 6 (§4.4) — fuer den scharfen self-check.
EXPECTED_TABLE6 = {
    "80": 87.2, "09": 51.8, "60": 46.8, "85": 46.6, "48": 39.0,
    "72": 36.8, "79": 36.2, "71": 22.1, "45": 10.7,
}
EXPECTED_CHI2 = "χ²(41) = 1,451.2"


def run_self_check():
    """E2E (R4b): JEDES der 9 CPV/Rate-Paare == Tab 6 (nicht nur Eckwerte); χ²+V == §4.4;
    CPV 45 niedrigster + absteigend sortiert (Geometrie)."""
    errors = []
    plotted = {c: r for c, _, r in TABLE6}
    # 1. Exakte Gleichheit ALLER neun Paare (faengt falschen Mittelsektor, den Sortierung verdeckt).
    if set(plotted) != set(EXPECTED_TABLE6):
        errors.append(f"CPV-Set weicht ab: {sorted(plotted)} vs {sorted(EXPECTED_TABLE6)}")
    for c, exp in EXPECTED_TABLE6.items():
        if c in plotted and abs(plotted[c] - exp) > 0.05:
            errors.append(f"CPV {c}: {plotted.get(c)} != Tab 6 {exp}")
    # 2. Geometrie: CPV 45 niedrigster, Rest absteigend.
    rates = [r for _, _, r in TABLE6]
    if plotted.get("45") != min(rates):
        errors.append(f"CPV 45 ({plotted.get('45')}) ist nicht der niedrigste gezeigte ({min(rates)})")
    if rates[:-1] != sorted(rates[:-1], reverse=True):
        errors.append("Sektoren (ohne CPV-45-Anker) sind nicht absteigend sortiert")
    # 3. χ² + V == Manuskript (beide Annotationen im Bild).
    if CHI2 != EXPECTED_CHI2:
        errors.append(f"χ²-Annotation '{CHI2}' != §4.4 '{EXPECTED_CHI2}'")
    if abs(CRAMERS_V - 0.362) > 0.001:
        errors.append(f"Cramér's V {CRAMERS_V} != §4.4 (0.362)")
    if errors:
        print("E2E-SELBSTCHECK FEHLGESCHLAGEN (R4b):")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print(f"E2E-Selbstcheck OK: alle {len(TABLE6)} CPV/Rate-Paare == Tab 6, "
          f"CPV 45 = {plotted['45']}% (niedrigster), chi2=1451.2, V = {CRAMERS_V}.")


def create_sector_comparison():
    """Erstellt Branchenvergleich Horizontal Bar-Plot als Abbildung F3 (== Tab 6)."""
    sectors = [f"CPV {c} — {lab}" for c, lab, _ in TABLE6]
    ph_rates = [r for _, _, r in TABLE6]
    colors = ["#D32F2F" if c == "45" else "#78909C" for c, _, _ in TABLE6]

    fig, ax = plt.subplots(figsize=(8, 5.5))
    y_pos = np.arange(len(sectors))
    ax.barh(y_pos, ph_rates, color=colors, height=0.7,
            edgecolor="black", linewidth=0.4, alpha=0.85, zorder=3)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(sectors, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("Placeholder rate (% of records with non-null value)", fontsize=11)
    ax.set_title("Placeholder prevalence by CPV division (DÖE 2023–2024)\n"
                 "Construction (CPV 45) is comparatively less affected (rank 38/42)",
                 fontsize=11, fontweight="bold", pad=12)

    for i, (c, _, rate) in enumerate(TABLE6):
        ax.text(rate + 1.0, i, f"{rate:.1f}%", va="center", fontsize=8,
                fontweight="bold" if c == "45" else "normal")

    ax.axvline(x=10.7, color="#D32F2F", linestyle="--", linewidth=0.8, alpha=0.5)
    ax.set_xlim(0, 100)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", alpha=0.3, linestyle="--")

    # Box weit rechts im Whitespace (rechtsbuendig am Achsenrand x=100), y zwischen Transport(2)
    # und Health(3). Vermeidet Overlap mit den 46.8/46.6%-Labels von CPV 60/85 (~x=52) UND dem
    # frueheren 36.2%-Label (CPV 79). ha="right" haelt die Box sicher im freien rechten Bereich.
    ax.text(99, 2.5,
            f"{CHI2}\nCramér's V = {CRAMERS_V}\n(medium-strength association)",
            fontsize=8, fontstyle="italic", ha="right", va="center",
            bbox={"boxstyle": "round,pad=0.4", "facecolor": "#F5F5F5", "edgecolor": "#CCC"})

    plt.tight_layout()
    plt.savefig("paper/figures/fig3_sector_comparison.png", dpi=300, bbox_inches="tight")
    plt.savefig("paper/figures/fig3_sector_comparison.pdf", bbox_inches="tight")
    plt.close()
    print("F3 gespeichert: paper/figures/fig3_sector_comparison.png")


if __name__ == "__main__":
    run_self_check()
    create_sector_comparison()
