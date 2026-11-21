import pandas as pd


def load_mortage():
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=MORTGAGE30US"
    mortgage = pd.read_csv(url, parse_dates=['observation_date'])
    mortgage.columns = ['date', 'rate_30yr_fixed']
    mortgage['year_month'] = mortgage['date'].dt.to_period('M')
    mortgage_monthly = (
    mortgage.groupby('year_month')['rate_30yr_fixed']
    .mean()
    .reset_index()
    )

    return mortgage_monthly


def add_rates_to_sold(df):
    mortgage_monthly = load_mortage()
    df['year_month'] = pd.to_datetime(df['CloseDate']).dt.to_period('M')
    sold_with_rates = df.merge(mortgage_monthly, on='year_month', how='left')
    return sold_with_rates



def add_rates_to_list(df):
    mortgage_monthly = load_mortage()
    df['year_month'] = pd.to_datetime(df['ListingContractDate']).dt.to_period('M')

    listings_with_rates = df.merge(mortgage_monthly, on='year_month', how='left')
    return listings_with_rates
