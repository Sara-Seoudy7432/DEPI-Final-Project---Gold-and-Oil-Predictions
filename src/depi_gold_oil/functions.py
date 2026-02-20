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


def expand_monthly_to_daily_for_macro( 
        df_monthly,
        date_col="date",
        value_col="value",
        indicator_col="indicator_name",
        country_col="country",
        end_date=None,
        save_path=None
        ):
    # make a copy
    df = df_monthly.copy()
    df[date_col] = pd.to_datetime(df[date_col])
    df = df.sort_values(date_col)

    # Set start date
    start_date = "1/1/2016"
    start_date = pd.to_datetime(start_date)

    # Set end date
    if end_date is None:
        end_date = (df[date_col].max() + pd.offsets.MonthEnd(0))
    else:
        end_date = pd.to_datetime(end_date)

    # Calendar for business days
    daily_dates = pd.date_range(start=start_date, end=end_date, freq="B")
    daily = pd.DataFrame({date_col: daily_dates})

    # Merge + Forward fill
    df = daily.merge(
        df[[date_col, value_col, indicator_col, country_col]],
        on=date_col, how="left"
        )
    for col in df.columns:
        if col == date_col:
            continue
        df[col] = df[col].ffill()
        df[col] = df[col].bfill()
    # saving path
    if save_path:
        df.to_csv(save_path, index=False)
    return df
