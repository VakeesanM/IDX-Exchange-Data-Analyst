import pandas as pd
import geopandas as gpd

def create_features(df):

    def has(*cols):
        return all(c in df.columns for c in cols)

    if has('ClosePrice', 'OriginalListPrice'):
        df['PriceRatio'] = (df['ClosePrice'] / df['OriginalListPrice'])

    if has('ClosePrice', 'LivingArea'):
        df['PricePerSqFt'] = df['ClosePrice']/ df['LivingArea']
    
    if has('CloseDate'):
        close = pd.to_datetime(df['CloseDate'], errors='coerce')
        df['Year'] = close.dt.year
        df['Month'] = close.dt.month
        df['YrMo'] = close.dt.to_period('M').astype(str).where(close.notna())


    if has('PurchaseContractDate', 'ListingContractDate'):
        df['ListingToContractDays'] = (
            pd.to_datetime(df['PurchaseContractDate'], errors='coerce')
            - pd.to_datetime(df['ListingContractDate'], errors='coerce')
        ).dt.days
        
    if has('CloseDate', 'PurchaseContractDate'):
        df['ContractToCloseDays'] = (
            pd.to_datetime(df['CloseDate'], errors='coerce')
            - pd.to_datetime(df['PurchaseContractDate'], errors='coerce')
        ).dt.days
    return df


def add_school_district(df, gdf):
    out = df.copy()

    
    districts = gdf[~gdf["DistrictTy"].str.contains("High", case=False, na=False)].copy()
    districts = districts[["DistrictNa", "geometry"]]
    districts["_area"] = districts.geometry.area   

    lat = pd.to_numeric(out["Latitude"], errors="coerce")
    lon = pd.to_numeric(out["Longitude"], errors="coerce")
    valid = lat.between(-90, 90) & lon.between(-180, 180)

    points = gpd.GeoDataFrame(
        {"_idx": out.index[valid]},
        geometry=gpd.points_from_xy(lon[valid], lat[valid]),
        crs="EPSG:4326",
        index=out.index[valid],
    ).to_crs(districts.crs)  

    
    joined = gpd.sjoin(points, districts, how="left", predicate="intersects")

    
    joined = joined.sort_values("_area").loc[lambda x: ~x.index.duplicated(keep="first")]

    
    out["SchoolDistrict"] = joined["DistrictNa"].reindex(out.index)
    return out

