import pandas as pd
import geopandas as gpd
from data_cleaning import data_cleaning
from enrichment import add_rates_to_sold, add_rates_to_list
from feature_creation import create_features, add_school_district
from outlier_detection import drop_outliers


def data_pipeline(df, gdf, type=False):
    df = data_cleaning(df, type)
    df = add_rates_to_sold(df) if type else add_rates_to_list(df)
    df = create_features(df)
    df = add_school_district(df, gdf)
    df = drop_outliers(df)

    return df

if __name__ == '__main__':
    listing = pd.read_csv('data/Combined_Residential_Listings.csv')
    sold = pd.read_csv('data/Combined_Residential_Sold.csv')
    gdf = gpd.read_file('data/schooldata/DistrictAreas2425.shp')


    print("Running Listings through Data Pipeline!")
    processed_listings = data_pipeline(listing, gdf)
    print("Listings was fully processed!")
    print("======================================================================")
    print("Running Sold through Data Pipeline!")
    processed_sold = data_pipeline(sold, gdf, True)
    print("Sold was fully processed!")
    print("======================================================================")

    print("Processed Data information: ")
    print(f' Processed Listing Shape: {processed_listings.shape}')
    print(f' Processed Sold Shape: {processed_sold.shape}')

    print("======================================================================")
    print('Saving Dataset....')
    processed_listings.to_csv("data/final_listings.csv")
    print('Listing has been saved!')
    sold.to_csv("data/final_sold.csv")
    print('Sold has been saved!')

