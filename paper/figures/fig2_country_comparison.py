"""Abbildung F2: Laendervergleich — PH-Rate DE vs FR/IT/ES (Vollpopulation).

DATEN-IDENTITAET (R4): die geplotteten Raten + CIs == Manuskript Tabelle 4 (<100-EUR-Schwelle, §4.2).
E2E-SELBSTCHECK (R4b): run_self_check() prueft Raten/CIs gegen Tab 4 und die 6x/15x-Faktoren (DE/FR,
DE/IT am <100-EUR-Threshold, der im Bild gezeigte) gegen den Manuskript-Text; bricht bei Abweichung ab.
Stil-Vorlage: eforms-modification-economy/scripts/analysis/plot_fig1_cramers_v.py.
"""
import sys

import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 11,
    "axes.linewidth": 0.8,
    "figure.dpi": 300,
})

# Single source = Manuskript Tabelle 4 (<100-EUR-Schwelle, §4.2).
COUNTRIES = ["Germany", "France", "Spain", "Italy"]
PH_RATES = [13.84, 2.29, 6.48, 0.93]   # Tab 4 <100 EUR (DE 13.8, FR 2.3, ES 6.5, IT 0.9 gerundet)
N_TOTAL = [115_494, 149_228, 8_182, 9_096]
CI_LOWER = [13.64, 2.22, 5.96, 0.76]
CI_UPPER = [14.04, 2.37, 7.03, 1.15]


# Erwartung exakt aus Manuskript Tabelle 4 (<100-EUR-Schwelle, §4.2): (rate_gerundet, N, ci_lo, ci_hi).
EXPECTED_TAB4 = {
    "Germany": (13.8, 115_494, 13.64, 14.04),
    "France": (2.3, 149_228, 2.22, 2.37),
    "Spain": (6.5, 8_182, 5.96, 7.03),
    "Italy": (0.9, 9_096, 0.76, 1.15),
}


def run_self_check():
    """E2E (R4b): vollstaendige Tupel (rate, N, CI) == Tab 4; Faktoren DE/FR=6x, DE/IT=15x; CI enthaelt Rate."""
    errors = []
    actual = dict(zip(COUNTRIES, zip(PH_RATES, N_TOTAL, CI_LOWER, CI_UPPER)))
    if set(actual) != set(EXPECTED_TAB4):
        errors.append(f"Laender-Set weicht ab: {sorted(actual)} vs {sorted(EXPECTED_TAB4)}")
    for c, (exp_r, exp_n, exp_lo, exp_hi) in EXPECTED_TAB4.items():
        r, n, lo, hi = actual[c]
        if abs(round(r, 1) - exp_r) > 0.05:
            errors.append(f"{c}: Rate {r} rundet nicht auf Tab-4 {exp_r}")
        if n != exp_n:
            errors.append(f"{c}: N {n:,} != Tab-4 {exp_n:,}")
        if abs(lo - exp_lo) > 0.01 or abs(hi - exp_hi) > 0.01:
            errors.append(f"{c}: CI [{lo}, {hi}] != Tab-4 [{exp_lo}, {exp_hi}]")
        if not (lo <= r <= hi):
            errors.append(f"{c}: Rate {r} ausserhalb eigener CI [{lo}, {hi}]")
    # Faktoren im Bild (an France=6x, Italy=15x) == Manuskript §4.2.
    de = PH_RATES[0]
    f_fr, f_it = de / PH_RATES[1], de / PH_RATES[3]
    if round(f_fr) != 6:
        errors.append(f"DE/FR = {f_fr:.1f}x rundet nicht auf 6x (Bild-Label)")
    if round(f_it) != 15:
        errors.append(f"DE/IT = {f_it:.1f}x rundet nicht auf 15x (Bild-Label)")
    if errors:
        print("E2E-SELBSTCHECK FEHLGESCHLAGEN (R4b):")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print(f"E2E-Selbstcheck OK: vollstaendige Tupel == Tab 4, DE/FR = {f_fr:.1f}x, DE/IT = {f_it:.1f}x.")


def create_country_comparison():
    """Erstellt Laendervergleich Bar-Plot mit Vollpopulationsdaten."""
    countries = COUNTRIES
    ph_rates = PH_RATES
    n_total = N_TOTAL
    ci_lower = CI_LOWER
    ci_upper = CI_UPPER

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

    # Faktoren relativ zu Deutschland am strikten <2-EUR-Threshold (s. Caption),
    # an France und Italy verankert \u2014 die beiden Endpunkte der "6\u201315\u00d7"-Spanne.
    # Spain ausgelassen, weil dort <100-EUR (Balken: 6.5%) und <2-EUR (1.6%) stark
    # divergieren (Framework-Contract-Artefakte) \u2014 ein Faktor-Label am 6.5%-Balken
    # w\u00fcrde die beiden Schwellen optisch vermischen.
    # Hoch genug ueber den zweizeiligen Wert-Labels platziert, um Ueberlappung
    # zu vermeiden (Wert-Label belegt ~2.5 %-Punkte Hoehe ueber dem Balken).
    for i, label in {1: "DE = 6\u00d7 France", 3: "DE = 15\u00d7 Italy"}.items():
        ax.annotate(label, xy=(i, ph_rates[i] + yerr_upper[i] + 3.6),
                    fontsize=9, fontweight="bold", color="#888", ha="center")

    plt.tight_layout()
    plt.savefig("paper/figures/fig2_country_comparison.png", dpi=300,
                bbox_inches="tight")
    plt.savefig("paper/figures/fig2_country_comparison.pdf",
                bbox_inches="tight")
    plt.close()
    print("F2 gespeichert: paper/figures/fig2_country_comparison.png")


if __name__ == "__main__":
    run_self_check()
    create_country_comparison()
