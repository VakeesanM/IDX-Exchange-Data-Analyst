import pandas as pd

def drop_outliers(df):
    """
    
    Drops rows that have outlier values in Price ration, Day on Market or Price per square feet. 
    """

    cols_to_drop = ['PriceRatio', 'DaysOnMarket','PricePerSqFt']
    cols = [col for col in cols_to_drop if col in df.columns]
    outlier = pd.Series(False, index=df.index)

    for col in cols:
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        iqr = q3-q1
        lower = q1 - (1.5 * iqr)
        upper = q3 + (1.5 * iqr)

        is_outlier = df[(df[col] >= lower) and (df[col] <= upper)]
        outlier |= is_outlier
        
    print(f"Dropped {outlier.sum()} rows total (checked columns: {cols})")
    return df.loc[~outlier].copy()

