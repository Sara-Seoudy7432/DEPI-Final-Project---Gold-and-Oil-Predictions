__all__ = ["clean_market_data", "clean_macro_data"]

import pandas as pd


def clean_market_data(
    file_path,
    asset_name,
    date_column="date",
    keep_columns=None,
    rename_dict=None,
    date_slice_10=False,
    start_date=None,
    save_path=None
):

    # Read file
    df = pd.read_csv(file_path)
    # Lowercase column names
    df.columns = [col.lower() for col in df.columns]
    # optionally slice date string (e.g., "2020-01-01T00:00:00Z"->"2020-01-01")
    if date_slice_10 and date_column in df.columns:
        df[date_column] = df[date_column].astype(str).str[:10]
    # Select columns if provided
    if keep_columns:
        df = df[keep_columns]
    # Rename columns if provided
    if rename_dict:
        df = df.rename(columns=rename_dict)
    # Convert date
    df[date_column] = pd.to_datetime(df[date_column], errors="coerce")
    # Filter by start date if provided
    if start_date:
        df = df[df[date_column] > pd.to_datetime(start_date)]
    # Convert price columns
    for col in ["open", "high", "low", "close"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").round(2)
    # Convert volume
    if "volume" in df.columns:
        df["volume"] = pd.to_numeric(df["volume"], errors="coerce")
    # Insert asset name
    df.insert(1, "asset_name", asset_name)
    # Save if path provided
    if save_path:
        df.to_csv(save_path, index=False)
    return df


def clean_macro_data(
    file_path,
    indicator_name,
    country_name,
    rename_dict=None,
    date_column="date",
    start_date=None,
    save_path=None,
):
    # Read file
    df = pd.read_csv(file_path)
    # Lowercase column names
    df.columns = [col.lower() for col in df.columns]
    if rename_dict:
        df = df.rename(columns=rename_dict)
    df[date_column] = pd.to_datetime(df[date_column], errors="coerce")
    # Filter by start date if provided
    if start_date:
        df = df[df[date_column] > pd.to_datetime(start_date)]
    if "value" in df.columns:
        df["value"] = pd.to_numeric(df["value"], errors="coerce")
    # Insert country name
    df.insert(1, "country", country_name)
    # Insert Indicator name
    df.insert(2, "indicator_name", indicator_name)
    # Save if path provided
    if save_path:
        df.to_csv(save_path, index=False)
    return df
