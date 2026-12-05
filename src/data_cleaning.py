import pandas as pd

def drop_cols(df, threshold=0.7):
    """

    Drops all columns that have a missing value % over the threshold.

    The default threshold is 70% NA Values.

    """

    na_pct = df.isna().mean()
    cols_to_drop = na_pct[na_pct > threshold].index.tolist()
    print(f'{len(cols_to_drop)} were dropped; {cols_to_drop}')
    return df.drop(columns=cols_to_drop)

def convert_cols_to_time(df):

    """
    Converts CloseDate, PurchaseContractDate, ListingContractDate, and ContractStatusChangeDate in the dataframe, if they exist, to date time format.
    
    """

    date_cols = [
        "CloseDate",
        "PurchaseContractDate",
        "ListingContractDate",
        "ContractStatusChangeDate",
    ]

    df = df.copy()
    cols = [col for col in date_cols if col in df.columns]

    for col in cols:
        df[col] = pd.to_datetime(df[col])

    print(f"Converted to datetime: {cols}")
    return df

def drop_invalid_values(df):
    """
    Drops a row in a column if any of the following are true about that row:

    * ClosePrice <= 0
    * LivingArea <= 0
    * DaysOnMarket < 0
    * negative Bedrooms or Bathrooms
    
    """

    cols_to_drop = ['BathroomsTotalInteger', 'BedroomsTotal', 'ClosePrice', 'LivingArea', 'DaysOnMarket']

    cols = [col for col in cols_to_drop if col in df.columns]
    rules = {
            'ClosePrice': lambda s: s <= 0,
            'LivingArea': lambda s: s <= 0,
            'DaysOnMarket': lambda s: s < 0,
            'BedroomsTotal': lambda s: s < 0,
            'BathroomsTotalInteger': lambda s: s < 0,
        }
    invalid = pd.Series(False, index=df.index)
    for col in cols:
        invalid |= rules[col](df[col])

    print(f"Dropped {invalid.sum()} rows with invalid values "
          f"(checked columns: {cols})")

    return df.loc[~invalid].copy()


def date_consistency_checks(df):
    """
    Creates flags on rows with invalid dates, and drops them. 
    """
    df['drop_flag'] = False
    df['listing_after_close_flag'] = df['ListingContractDate'] > df['CloseDate']
    df['purchase_after_close_flag'] = df['PurchaseContractDate'] > df['CloseDate']
    df['negative_flag'] = df['DaysOnMarket'] < 0

    flags = ['listing_after_close_flag', 'purchase_after_close_flag', 'negative_flag']

    for flag in flags:
        df['drop_flag'] = df[flag] | df['drop_flag']
    print(f"Dropped {df['drop_flag'].sum()} rows with invalid dates ")
    return df.loc[~df['drop_flag']].drop(columns=flags + ['drop_flag'])

def geo_consistency_checks(df):
    """
        Creates flags on rows with invalid geographic data, and drops them. 
    """
    df['drop_flag'] = False
    df['missing_coords'] = df['Latitude'].isna() | df['Longitude'].isna()

    df['invalid_lat_or_long'] = (df['Latitude'] == 0) | (df['Longitude'] == 0)

    df['Long_greater_0'] = df['Longitude'] > 0

    df['out_of_state_flag'] = ~(
        df['Longitude'].between(-125, -110) &
        df['Latitude'].between(30, 45)
    )

    flags = ['missing_coords', 'invalid_lat_or_long', 'Long_greater_0', 'out_of_state_flag']

    for flag in flags:
        df['drop_flag'] = df[flag] | df['drop_flag']
    print(f"Dropped {df['drop_flag'].sum()} rows with invalid dates ")
    return df.loc[~df['drop_flag']].drop(columns=flags + ['drop_flag'])
    
def data_cleaning(df, type=False): # Type here refers to sold or listing. Sold is True, Listing is False
    df = drop_cols(df)
    df = convert_cols_to_time(df)
    df = drop_invalid_values(df)
    if type:
        df = date_consistency_checks(df)
    df = geo_consistency_checks(df)
    return df