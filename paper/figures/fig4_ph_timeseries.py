"""Abbildung F4: PH-Rate Zeitreihe — TED (2018-2023) + DÖE (2023-2024)."""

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

    # Halbjahres-Kohorten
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


def compute_doe_ph_timeseries(doe_dir: str) -> pd.DataFrame:
    """Berechnet PH-Rate pro Monat aus DÖE-Daten."""
    import zipfile
    import io
    import os

    results = []
    for fname in sorted(os.listdir(doe_dir)):
        if not fname.endswith(".csv.zip"):
            continue
        month = fname.replace("doe_", "").replace(".csv.zip", "")
        zip_path = os.path.join(doe_dir, fname)

        try:
            with zipfile.ZipFile(zip_path) as zf:
                csv_name = zf.namelist()[0]
                with zf.open(csv_name) as f:
                    df = pd.read_csv(f, low_memory=False)

            # CPV 45 filtern
            cpv_col = None
            for col in df.columns:
                if "cpv" in col.lower():
                    cpv_col = col
                    break
            if cpv_col is None:
                continue

            df_cpv45 = df[df[cpv_col].astype(str).str.startswith("45")]

            # Wert-Spalte finden
            val_col = None
            for col in df.columns:
                if "val" in col.lower() and "total" in col.lower():
                    val_col = col
                    break
                if "amount" in col.lower():
                    val_col = col
                    break
                if "wert" in col.lower():
                    val_col = col
                    break

            if val_col is None:
                # Versuche Spalte mit 'value' oder 'betrag'
                for col in df.columns:
                    if "value" in col.lower() or "betrag" in col.lower():
                        val_col = col
                        break

            if val_col is None:
                continue

            df_cpv45[val_col] = pd.to_numeric(df_cpv45[val_col], errors="coerce")
            valid = df_cpv45.dropna(subset=[val_col])
            n_total = len(valid)
            n_ph = (valid[val_col] < 100).sum()

            if n_total > 10:
                results.append({
                    "period": month,
                    "source": "DÖE",
                    "n_total": n_total,
                    "n_ph": int(n_ph),
                    "ph_rate": n_ph / n_total * 100,
                })
        except Exception:
            continue

    return pd.DataFrame(results)


def create_ph_timeseries():
    """Erstellt PH-Rate Zeitreihe als Abbildung F4."""
    # TED-Daten
    ted_ts = compute_ted_ph_timeseries(
        "data/processed/ted_cpv45_de_2018_2023_clean.parquet"
    )

    # DÖE-Daten (falls verfuegbar)
    doe_ts = pd.DataFrame()
    try:
        doe_ts = compute_doe_ph_timeseries("data/raw/doe/")
    except Exception:
        pass

    fig, ax = plt.subplots(figsize=(9, 4.5))

    # TED
    if not ted_ts.empty:
        ax.plot(ted_ts["period"], ted_ts["ph_rate"], "o-",
                color="#1976D2", linewidth=2, markersize=6,
                label="TED (yearly)", zorder=4)

    # DÖE
    if not doe_ts.empty:
        ax.plot(doe_ts["period"], doe_ts["ph_rate"], "s--",
                color="#D32F2F", linewidth=1.5, markersize=5,
                label="DÖE (monthly)", zorder=4)

    # COVID-Shading
    if not ted_ts.empty:
        years = list(ted_ts["period"])
        if "2020" in years and "2021" in years:
            idx_2020 = years.index("2020")
            idx_2021 = years.index("2021")
            ax.axvspan(idx_2020 - 0.3, idx_2021 + 0.3, alpha=0.1,
                       color="#FFC107", label="COVID period", zorder=1)

    ax.set_ylabel("Placeholder rate (%)", fontsize=12)
    ax.set_xlabel("Period", fontsize=11)
    ax.set_title("Placeholder rate over time: TED (2018–2023) and DÖE (2023–2024)\n"
                 "CPV 45 (construction), Germany",
                 fontsize=11, fontweight="bold", pad=12)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.3, linestyle="--")
    ax.legend(fontsize=9, frameon=True, loc="upper right")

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
