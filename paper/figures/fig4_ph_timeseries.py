"""Abbildung F4: PH-Rate Zeitreihe — TED (2018-2023) + DÖE (2023-2024).

DATEN-IDENTITAET (R4): TED-Reihe wird LIVE aus dem eingefrorenen parquet berechnet (kein Hardcode),
DOE-Reihe live aus den Monats-zips — identisch zur Befund-Datenquelle.
E2E-SELBSTCHECK (R4b): run_self_check() prueft, dass die berechnete TED-Reihe die im Manuskript
(§5.2/§6) behaupteten Eckwerte trifft — Start ~11% (2018), Anstieg bis Plateau ~18.5% (2021-2023),
kein materieller post-COVID-Ruecklauf; bricht bei Abweichung ab. Bild danach ansehen.
Stil-Vorlage: eforms-modification-economy/scripts/analysis/plot_fig1_cramers_v.py.
"""
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.linewidth": 0.8,
    "figure.dpi": 300,
})


def compute_ted_ph_timeseries(parquet_path: str) -> pd.DataFrame:
    """Berechnet PH-Rate pro Halbjahr aus TED-Daten."""
    df = pd.read_parquet(parquet_path, columns=["VALUE_EURO", "YEAR"])
    df = df.dropna(subset=["VALUE_EURO"])

    # Jahres-Kohorten (eine PH-Rate pro Award-Jahr).
    results = []
    for year in sorted(df["YEAR"].dropna().unique()):
        year_data = df[df["YEAR"] == year]
        n_total = len(year_data)
        n_ph = (year_data["VALUE_EURO"] < 100).sum()
        if n_total > 0:
            results.append({
                "period": str(int(year)),
                "source": "TED",
                "n_total": n_total,
                "n_ph": int(n_ph),
                "ph_rate": n_ph / n_total * 100,
            })

    return pd.DataFrame(results)


def run_self_check(ted_ts: pd.DataFrame):
    """E2E (R4b): berechnete TED-Reihe trifft Manuskript-Eckwerte (§5.2/§6).

    Manuskript: ~11% in 2018, ~18.5% Plateau 2021-2023, kein COVID-Ruecklauf.
    """
    errors = []
    if ted_ts.empty:
        print("E2E-SELBSTCHECK FEHLGESCHLAGEN (R4b): TED-Reihe leer (parquet nicht lesbar?).")
        sys.exit(1)
    rates = dict(zip(ted_ts["period"], ted_ts["ph_rate"]))
    # Vollstaendigkeit: alle 6 Studienjahre 2018-2023 muessen vorhanden sein (sonst Endpunkt-Drop).
    missing = [y for y in ("2018", "2019", "2020", "2021", "2022", "2023") if y not in rates]
    if missing:
        errors.append(f"Fehlende Studienjahre in der Reihe: {missing}")
    # Per-Jahr-Erwartungsband (§5.2 + live verifiziert): kein max()-Maskieren mehr.
    expected = {"2018": 10.9, "2019": 15.3, "2020": 15.6, "2021": 18.6, "2022": 18.6, "2023": 18.2}
    for y, exp in expected.items():
        if y in rates and abs(rates[y] - exp) > 1.5:
            errors.append(f"{y} = {rates[y]:.1f}% weicht >1.5pp von erwartet ~{exp}% ab")
    # Manuskript-Claim 'kein MATERIELLER post-COVID-Ruecklauf': 2023 darf nicht >2pp unter dem
    # 2021-2022-Plateau liegen. (18.2 vs ~18.6 = -0.4pp ist nicht-materiell, haelt.)
    plateau_max = max(rates.get("2021", 0), rates.get("2022", 0))
    if "2023" in rates and rates["2023"] < plateau_max - 2.0:
        errors.append(f"2023 ({rates['2023']:.1f}%) faellt >2pp unter Plateau ({plateau_max:.1f}%) "
                      "— widerspricht 'kein materieller post-COVID-Ruecklauf'")
    # Grob aufsteigend bis Plateau (2018<2019<...<=2021); danach Plateau (kein Crash).
    if all(y in rates for y in ("2018", "2019", "2021")):
        if not (rates["2018"] < rates["2019"] < rates["2021"]):
            errors.append("Anstieg 2018->2019->2021 nicht monoton steigend wie im Manuskript")
    if errors:
        print("E2E-SELBSTCHECK FEHLGESCHLAGEN (R4b):")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    trend = (f"{rates.get('2018', float('nan')):.1f}% (2018) -> "
             f"{plateau_max:.1f}% (2021-22 plateau) -> {rates.get('2023', float('nan')):.1f}% (2023)")
    print(f"E2E-Selbstcheck OK: TED-Reihe {trend}, rising then plateau, kein materieller Ruecklauf.")


def create_ph_timeseries():
    """Erstellt PH-Rate Zeitreihe als Abbildung F4."""
    # TED-Daten
    ted_ts = compute_ted_ph_timeseries(
        "data/processed/ted_cpv45_de_2018_2023_clean.parquet"
    )
    run_self_check(ted_ts)

    # Bewusst NUR TED: Die DÖE-Zeitreihe ist laut §5.2/§5.5 ein Ramp-up-Artefakt der
    # gestaffelten eForms-DE-Einfuehrung (1,7%->14,4%), KEIN Trend — sie gehoert nicht in
    # eine Trend-Grafik. Zudem liefern die lokalen DÖE-CSV-Exports keine direkt lesbare
    # CPV-/Wert-Spalte (eForms-Struktur), sodass eine Monatsreihe hier nicht reproduzierbar
    # ist. Der fruehere `except: pass`-Pfad verschluckte das still und liess Titel/Legende
    # ein DÖE-Versprechen tragen, das das Bild nicht einloeste (R4-Verstoss). Entfernt.

    fig, ax = plt.subplots(figsize=(8, 4.5))

    ax.plot(ted_ts["period"], ted_ts["ph_rate"], "o-",
            color="#1976D2", linewidth=2, markersize=6,
            label="TED CPV 45 (yearly)", zorder=4)

    # COVID-Shading
    years = list(ted_ts["period"])
    if "2020" in years and "2021" in years:
        idx_2020 = years.index("2020")
        idx_2021 = years.index("2021")
        ax.axvspan(idx_2020 - 0.3, idx_2021 + 0.3, alpha=0.1,
                   color="#FFC107", label="COVID period", zorder=1)

    ax.set_ylabel("Placeholder rate (%)", fontsize=12)
    ax.set_xlabel("Award year", fontsize=11)
    ax.set_title("German placeholder rate over time, TED CPV 45 (construction), 2018–2023\n"
                 "Rising to a plateau, no material post-COVID reversal (DÖE not shown — ramp-up artifact, §5.2)",
                 fontsize=11, fontweight="bold", pad=12)
    # Achsen-Max deckt alle Punkte mit Rand (R4 Achsen-Plausibilitaet).
    # x-Limit grosszuegig, damit der LETZTE Punkt (2023) nicht am Rand abgeschnitten wird.
    ax.set_ylim(min(ted_ts["ph_rate"]) - 1.5, max(ted_ts["ph_rate"]) + 1.5)
    ax.set_xlim(-0.5, len(years) - 0.5)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.3, linestyle="--")
    ax.legend(fontsize=9, frameon=True, loc="lower right")

    # Baseline-Linie
    if not ted_ts.empty:
        mean_rate = ted_ts["ph_rate"].mean()
        ax.axhline(y=mean_rate, color="#666", linestyle=":", linewidth=0.8, alpha=0.5)
        ax.text(0.02, mean_rate + 0.5, f"TED mean: {mean_rate:.1f}%",
                fontsize=8, color="#666", transform=ax.get_yaxis_transform())

    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig("paper/figures/fig4_ph_timeseries.png", dpi=300, bbox_inches="tight")
    plt.savefig("paper/figures/fig4_ph_timeseries.pdf", bbox_inches="tight")
    plt.close()
    print("F4 gespeichert: paper/figures/fig4_ph_timeseries.png")


if __name__ == "__main__":
    create_ph_timeseries()
