"""ETL-Pipeline: Bereinigter Datensatz -> strukturierte Tabellen.

Transformiert den flachen Parquet-Datensatz in normalisierte Tabellen
(buyers, suppliers, tenders) mit Entity-Resolution-IDs.

Verwendung:
    python scripts/etl/load_to_db.py
"""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


@dataclass
class TransformResult:
    """Ergebnis einer Transformation."""

    df: pd.DataFrame
    records_input: int
    records_output: int


def transform_buyers(
    df: pd.DataFrame,
    buyer_mapping: pd.DataFrame,
) -> TransformResult:
    """Transformiert Auftraggeber-Daten in Buyer-Tabelle."""
    merged = df[
        ["CAE_NAME", "CAE_TYPE", "MAIN_ACTIVITY", "CAE_TOWN"]
    ].drop_duplicates(subset=["CAE_NAME"])
    merged = merged.merge(
        buyer_mapping[["raw_name", "canonical_name", "canonical_id"]],
        left_on="CAE_NAME",
        right_on="raw_name",
        how="left",
    )

    buyers = []
    for canonical_id, group in merged.groupby("canonical_id"):
        raw_names = group["raw_name"].dropna().unique().tolist()
        cae_type = None
        if not group["CAE_TYPE"].isna().all():
            cae_type = group["CAE_TYPE"].mode().iloc[0]
        main_activity = None
        if not group["MAIN_ACTIVITY"].isna().all():
            main_activity = group["MAIN_ACTIVITY"].mode().iloc[0]
        town = None
        if not group["CAE_TOWN"].isna().all():
            town = group["CAE_TOWN"].mode().iloc[0]

        buyers.append(
            {
                "id": canonical_id,
                "canonical_name": group["canonical_name"].iloc[0],
                "raw_names": raw_names,
                "cae_type": cae_type,
                "main_activity": main_activity,
                "town": town,
            }
        )

    result_df = pd.DataFrame(buyers)
    return TransformResult(
        df=result_df,
        records_input=len(df["CAE_NAME"].unique()),
        records_output=len(result_df),
    )


def transform_suppliers(
    df: pd.DataFrame,
    supplier_mapping: pd.DataFrame,
) -> TransformResult:
    """Transformiert Auftragnehmer-Daten in Supplier-Tabelle."""
    win_df = (
        df[["WIN_NAME", "WIN_TOWN", "WIN_COUNTRY_CODE", "B_CONTRACTOR_SME"]]
        .dropna(subset=["WIN_NAME"])
        .drop_duplicates(subset=["WIN_NAME"])
    )

    win_df = win_df.merge(
        supplier_mapping[["raw_name", "canonical_name", "canonical_id"]],
        left_on="WIN_NAME",
        right_on="raw_name",
        how="left",
    )

    suppliers = []
    for canonical_id, group in win_df.groupby("canonical_id"):
        raw_names = group["raw_name"].dropna().unique().tolist()
        town = None
        if not group["WIN_TOWN"].isna().all():
            town = group["WIN_TOWN"].mode().iloc[0]
        country_code = None
        if not group["WIN_COUNTRY_CODE"].isna().all():
            country_code = group["WIN_COUNTRY_CODE"].mode().iloc[0]
        is_sme = None
        if not group["B_CONTRACTOR_SME"].isna().all():
            is_sme = group["B_CONTRACTOR_SME"].mode().iloc[0]

        suppliers.append(
            {
                "id": canonical_id,
                "canonical_name": group["canonical_name"].iloc[0],
                "raw_names": raw_names,
                "town": town,
                "country_code": country_code,
                "is_sme": is_sme,
            }
        )

    result_df = pd.DataFrame(suppliers)
    return TransformResult(
        df=result_df,
        records_input=len(df["WIN_NAME"].dropna().unique()),
        records_output=len(result_df),
    )


def transform_tenders(
    df: pd.DataFrame,
    buyer_mapping: pd.DataFrame,
    supplier_mapping: pd.DataFrame,
) -> TransformResult:
    """Transformiert Tender-Daten mit Entity-IDs."""
    buyer_map_dict = dict(
        zip(buyer_mapping["raw_name"], buyer_mapping["canonical_id"])
    )
    supplier_map_dict = dict(
        zip(supplier_mapping["raw_name"], supplier_mapping["canonical_id"])
    )

    result = pd.DataFrame(
        {
            "notice_id": df["ID_NOTICE_CAN"],
            "year": df["YEAR"],
            "dt_dispatch": pd.to_datetime(
                df["DT_DISPATCH"], dayfirst=True, errors="coerce"
            ),
            "dt_award": pd.to_datetime(
                df["DT_AWARD"], dayfirst=True, errors="coerce"
            ),
            "cpv": df["CPV"],
            "procedure_type": df["TOP_TYPE"],
            "notice_type": df["ID_TYPE"],
            "value_euro": df["VALUE_EURO"],
            "award_value_euro": df.get("AWARD_VALUE_EURO"),
            "award_est_value_euro": df.get("AWARD_EST_VALUE_EURO"),
            "number_offers": df["NUMBER_OFFERS"],
            "buyer_id": df["CAE_NAME"].map(buyer_map_dict),
            "supplier_id": df["WIN_NAME"].map(supplier_map_dict),
            "nuts_code": df.get("TAL_LOCATION_NUTS"),
            "lots_number": df.get("LOTS_NUMBER"),
            "is_framework": df.get("B_FRA_AGREEMENT", pd.Series(dtype=object)).apply(
                lambda x: x == "Y" if pd.notna(x) else None
            ),
            "is_cancelled": df["CANCELLED"].apply(lambda x: x == 1),
            "has_corrections": df["CORRECTIONS"].apply(lambda x: x > 0),
            "title": df.get("TITLE"),
            "data_source": df["data_source"],
        }
    )

    return TransformResult(
        df=result,
        records_input=len(df),
        records_output=len(result),
    )
