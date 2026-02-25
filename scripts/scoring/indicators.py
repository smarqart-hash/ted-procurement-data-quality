"""Integritaets-Indikatoren fuer TED-Vergabedaten.

Jeder Indikator liefert einen Score zwischen 0.0 und 1.0.
NaN = nicht berechenbar (fehlende Daten).
"""
import numpy as np
import pandas as pd


# === Design-Entscheidung D-01: TOP_TYPE Mapping ===
PROCEDURE_SCORE_MAP = {
    "OPE": 0.0,   # Offenes Verfahren
    "RES": 0.3,   # Nichtoffenes Verfahren
    "NIC": 0.5,   # Verhandlung mit Bekanntmachung
    "NOC": 0.8,   # Verhandlung ohne Bekanntmachung
    "AWP": 1.0,   # Direktvergabe
    "COD": 0.5,   # Wettbewerblicher Dialog
    "NOP": 0.5,   # Sonderfall
    "INP": 0.5,   # Innovationspartnerschaft
    "NIP": 0.5,   # Sonderfall
}

# Verfahrensarten ohne vorherige oeffentliche Bekanntmachung
NO_PUBLICATION_TYPES = frozenset(["NOC", "AWP"])

# EU-Schwellenwerte Bau pro Periode
THRESHOLDS = {
    2018: 5_548_000, 2019: 5_548_000,
    2020: 5_350_000, 2021: 5_350_000,
    2022: 5_382_000, 2023: 5_382_000,
}


def compute_single_bidder(df: pd.DataFrame) -> pd.Series:
    """Indikator 1: Einzelbieter mit CPV-Normalisierung (Z-Score).

    Score = 1 - (percentile_rank innerhalb CPV-Gruppe).
    Weniger Bieter = hoeherer Score.
    NaN wenn NUMBER_OFFERS fehlt.
    """
    scores = pd.Series(np.nan, index=df.index, dtype=float)
    mask = df["NUMBER_OFFERS"].notna()

    if mask.sum() == 0:
        return scores

    # CPV-Division (5-stellig) fuer Normalisierung
    cpv_div = df["CPV"].astype(str).str[:5]

    for cpv, group_idx in df[mask].groupby(cpv_div[mask]).groups.items():
        group_offers = df.loc[group_idx, "NUMBER_OFFERS"]
        if len(group_offers) < 5:
            # Zu kleine Gruppe: einfacher binaerer Score
            scores.loc[group_idx] = (group_offers == 1).astype(float)
        else:
            # Perzentil-Rang: weniger Bieter = hoeherer Score
            ranks = group_offers.rank(pct=True, method="average")
            scores.loc[group_idx] = 1.0 - ranks

    return scores.clip(0.0, 1.0)


def compute_procedure_type(df: pd.DataFrame) -> pd.Series:
    """Indikator 3: Verfahrenswechsel (abgestuft).

    Fester Score pro Verfahrensart (kein Z-Score noetig).
    NaN wenn TOP_TYPE fehlt.
    """
    return df["TOP_TYPE"].map(PROCEDURE_SCORE_MAP)


def compute_contract_amendments(df: pd.DataFrame) -> pd.DataFrame:
    """Indikator 8: Vertragsnachtraege.

    TED-Datenmodell: Modifications (ID_TYPE=6) haben eigene ID_NOTICE_CAN,
    die NICHT mit den CAN-IDs (ID_TYPE=3) uebereinstimmen.
    Daher Zaehlung auf Buyer-Ebene (CAE_NAME): Modification-Rate pro Buyer.
    Score = min(buyer_mod_rate / median_mod_rate, 1.0).

    Gibt DataFrame mit ID_NOTICE_CAN + score zurueck.
    """
    cans = df[df["ID_TYPE"] == 3]
    mods = df[df["ID_TYPE"] == 6]

    if len(mods) == 0 or "CAE_NAME" not in df.columns:
        all_notices = df["ID_NOTICE_CAN"].drop_duplicates().to_frame()
        all_notices["score"] = 0.0
        return all_notices[["ID_NOTICE_CAN", "score"]]

    # Zaehle Mods und CANs pro Buyer
    mods_per_buyer = mods.groupby("CAE_NAME").size().rename("mod_count")
    cans_per_buyer = cans.groupby("CAE_NAME").size().rename("can_count")

    buyer_stats = pd.DataFrame({"mod_count": mods_per_buyer, "can_count": cans_per_buyer}).fillna(0)
    buyer_stats["mod_rate"] = buyer_stats["mod_count"] / buyer_stats["can_count"].clip(lower=1)

    # Normalisierung: Score relativ zum Median
    median_rate = buyer_stats["mod_rate"].median()
    if median_rate <= 0:
        median_rate = buyer_stats[buyer_stats["mod_rate"] > 0]["mod_rate"].median()
    if pd.isna(median_rate) or median_rate <= 0:
        median_rate = 1.0

    buyer_stats["score"] = (buyer_stats["mod_rate"] / (median_rate * 3)).clip(0.0, 1.0)

    # Zurueck auf Notice-Ebene (alle unique IDs aus dem Input)
    all_notices = df["ID_NOTICE_CAN"].drop_duplicates().to_frame()
    # Buyer-Zuordnung: erste CAE_NAME pro Notice
    notice_buyer = df.drop_duplicates(subset=["ID_NOTICE_CAN"])[["ID_NOTICE_CAN", "CAE_NAME"]]
    all_notices = all_notices.merge(notice_buyer, on="ID_NOTICE_CAN", how="left")
    all_notices = all_notices.merge(
        buyer_stats[["score"]].reset_index(), on="CAE_NAME", how="left"
    )
    all_notices["score"] = all_notices["score"].fillna(0.0)

    return all_notices[["ID_NOTICE_CAN", "score"]]


def compute_repeat_winner(df: pd.DataFrame) -> pd.Series:
    """Indikator 4: Wiederholter Zuschlag (CPV-normalisiert).

    Misst wie oft ein Supplier bei einem Buyer gewinnt,
    relativ zum CPV-Marktdurchschnitt.
    NaN wenn WIN_NAME fehlt.
    """
    scores = pd.Series(np.nan, index=df.index, dtype=float)
    mask = df["WIN_NAME"].notna()

    if mask.sum() == 0:
        return scores

    # Paarzaehlung
    pair_counts = (
        df[mask]
        .groupby(["CAE_NAME", "WIN_NAME"])
        .size()
        .rename("pair_count")
        .reset_index()
    )

    # CPV-Division fuer Normalisierung
    cpv_div = df["CPV"].astype(str).str[:5]

    # Median Pair-Count pro CPV als Baseline
    df_with_cpv = df[mask].assign(cpv_div=cpv_div[mask])
    pair_counts_with_cpv = df_with_cpv.merge(
        pair_counts, on=["CAE_NAME", "WIN_NAME"], how="left"
    )

    for cpv, group in pair_counts_with_cpv.groupby("cpv_div"):
        median_count = group["pair_count"].median()
        if median_count < 1:
            median_count = 1.0
        group_scores = (group["pair_count"] / (median_count * 3)).clip(0.0, 1.0)
        scores.loc[group.index] = group_scores.values

    return scores


def compute_no_publication(df: pd.DataFrame) -> pd.Series:
    """Indikator 7: Keine Bekanntmachung (binaer).

    Proxy: TOP_TYPE in ['NOC', 'AWP'] = vergeben ohne oeffentliche Ausschreibung.
    Score: 1.0 wenn keine Bekanntmachung, 0.0 sonst.
    NaN wenn TOP_TYPE fehlt.
    """
    result = pd.Series(np.nan, index=df.index, dtype=float)
    mask = df["TOP_TYPE"].notna()
    result[mask] = df.loc[mask, "TOP_TYPE"].isin(NO_PUBLICATION_TYPES).astype(float)
    return result


def compute_short_deadline(df: pd.DataFrame) -> pd.Series:
    """Indikator 2: Auffaellig kurze Vergabedauer.

    Misst abs(DT_AWARD - DT_DISPATCH) in Tagen.
    Z-Score innerhalb CPV + Verfahrensart.
    Kurze Dauer = hoher Score.
    """
    scores = pd.Series(np.nan, index=df.index, dtype=float)

    dt_dispatch = pd.to_datetime(df["DT_DISPATCH"], dayfirst=True, errors="coerce")
    dt_award = pd.to_datetime(df["DT_AWARD"], dayfirst=True, errors="coerce")
    duration = (dt_award - dt_dispatch).dt.days.abs()

    mask = duration.notna()
    if mask.sum() < 10:
        return scores

    cpv_div = df["CPV"].astype(str).str[:5]
    group_key = cpv_div + "_" + df["TOP_TYPE"].fillna("UNK")

    for key, group_idx in df[mask].groupby(group_key[mask]).groups.items():
        group_dur = duration.loc[group_idx]
        if len(group_dur) < 5:
            continue
        median_dur = group_dur.median()
        std_dur = group_dur.std()
        if std_dur == 0 or pd.isna(std_dur):
            scores.loc[group_idx] = 0.0
            continue
        # Z-Score: negative = kuerzer als Median = auffaelliger
        z = (group_dur - median_dur) / std_dur
        # Umkehren und normalisieren: kurze Dauer = hoher Score
        normalized = (-z).clip(-3, 3)  # Cap bei +-3 Sigma
        scores.loc[group_idx] = ((normalized + 3) / 6).clip(0.0, 1.0)

    return scores


def compute_price_anomaly(df: pd.DataFrame) -> pd.Series:
    """Indikator 5: Intra-CPV-Wertvergleich (Z-Score).

    Misst wie stark VALUE_EURO vom CPV+Jahr-Median abweicht.
    Extreme Werte (hoch oder niedrig) = hoher Score.
    NaN wenn VALUE_EURO fehlt oder CPV-Gruppe < 10 Records.
    """
    scores = pd.Series(np.nan, index=df.index, dtype=float)
    mask = df["VALUE_EURO"].notna() & (df["VALUE_EURO"] > 0)

    if mask.sum() < 10:
        return scores

    # Log-Transform fuer bessere Normalverteilung
    log_value = np.log1p(df.loc[mask, "VALUE_EURO"])
    cpv_div = df["CPV"].astype(str).str[:5]
    group_key = cpv_div[mask].astype(str) + "_" + df.loc[mask, "YEAR"].astype(str)

    for key, group_idx in df[mask].groupby(group_key).groups.items():
        if len(group_idx) < 10:
            continue  # Zu kleine Gruppe
        group_vals = log_value.loc[group_idx]
        median_val = group_vals.median()
        std_val = group_vals.std()
        if std_val == 0 or pd.isna(std_val):
            scores.loc[group_idx] = 0.0
            continue
        z = ((group_vals - median_val) / std_val).abs()
        scores.loc[group_idx] = (z / z.max()).clip(0.0, 1.0) if z.max() > 0 else 0.0

    return scores


def compute_contract_splitting(df: pd.DataFrame) -> pd.Series:
    """Indikator 6: Auftragssplitting (Zeitfenster-Ansatz).

    Gleicher Buyer + CPV-Division + Zeitfenster 60 Tage.
    Score basierend auf Naehe der Cluster-Summe zum EU-Schwellenwert.
    """
    scores = pd.Series(0.0, index=df.index, dtype=float)

    dt_dispatch = pd.to_datetime(df["DT_DISPATCH"], dayfirst=True, errors="coerce")
    mask = dt_dispatch.notna() & df["VALUE_EURO"].notna()

    if mask.sum() < 5:
        return scores

    cpv_div = df["CPV"].astype(str).str[:5]
    df_work = df[mask].assign(
        dt_parsed=dt_dispatch[mask],
        cpv_div=cpv_div[mask],
    ).sort_values("dt_parsed")

    for (buyer, cpv), group in df_work.groupby(["CAE_NAME", "cpv_div"]):
        if len(group) < 2:
            continue

        dates = group["dt_parsed"].values
        values = group["VALUE_EURO"].values
        years = group["YEAR"].values
        indices = group.index

        for i in range(len(group)):
            # Finde alle Vergaben innerhalb 60 Tagen
            dt_i = dates[i]
            window_mask = (
                np.abs(
                    (dates - dt_i).astype("timedelta64[D]").astype(float)
                )
                <= 60
            )
            cluster_sum = values[window_mask].sum()
            cluster_size = window_mask.sum()

            if cluster_size < 2:
                continue

            # Schwellenwert fuer das Jahr
            year_i = int(years[i])
            threshold = THRESHOLDS.get(year_i, 5_382_000)

            # Naehe zum Schwellenwert (+-15%)
            proximity = abs(cluster_sum - threshold) / threshold
            if proximity <= 0.15:
                score = 1.0 - (proximity / 0.15)  # Naeher = hoeher
            elif cluster_sum < threshold:
                score = max(0.0, 0.3 * (1.0 - proximity))  # Unter Schwellenwert
            else:
                score = 0.0  # Ueber Schwellenwert = kein Splitting-Anreiz

            scores.loc[indices[i]] = max(scores.loc[indices[i]], score)

    return scores.clip(0.0, 1.0)
