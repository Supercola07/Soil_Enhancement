#%%
import rasterio
import numpy as np
import pandas as pd
import geopandas as gpd
from Global_variables import PATH
from shapely.geometry import Point
from IPython.display import display
from rasterio.features import rasterize



def Samples():
    climate = pd.read_csv(f"D:\\APSIM_Database_0.1deg\\0.Samples\\Climate_samples.csv", header=0)
    soil = pd.read_csv(f"D:\\APSIM_Database_0.1deg\\0.Samples\\Soil_samples.csv", header=0)
    sm = pd.read_csv(f"D:\\APSIM_Database_0.1deg\\0.Samples\\SM_samples.csv", header=0)
    sample = climate.copy()
    sample['Climate_Rater'] = 'T'
    sample['Soil_Rater'] = soil['Soil_Rater']
    sample['SM_Raster'] = sm['SM_Raster']
    sample = sample[['Lon_Lat','Lon','Lat','Climate_Rater','Soil_Rater','SM_Raster']]
    sample = sample[(sample['Climate_Rater']=='T')&(sample['Soil_Rater']=='T')&(sample['SM_Raster']=='T')]
    # ++++++ BG ++++++
    data = gpd.read_file(PATH+'\\0_Database\\Database.gdb', layer='BG')
    geometry = [Point(xy) for xy in zip(sample.Lon, sample.Lat)]
    gdf = gpd.GeoDataFrame(sample, geometry=geometry, crs=data.crs)
    result = gpd.sjoin(gdf, data[['Region', 'geometry']], how='left', predicate='intersects')
    sample = pd.merge(sample,result[['Lon_Lat','Region']], on='Lon_Lat', how='left')
    sample.dropna(inplace=True)
    sample.reset_index(inplace=True,drop=True)
    # ++++++ China_climate_zones ++++++
    data = gpd.read_file(PATH+'\\0_Database\\Database.gdb', layer='China_climate_zones')
    geometry = [Point(xy) for xy in zip(sample.Lon, sample.Lat)]
    gdf = gpd.GeoDataFrame(sample, geometry=geometry, crs=data.crs)
    data.index=data['Code'].values
    data.loc[[1,2,3],'Climate_zone'] = 1 
    data.loc[[4,5,6],'Climate_zone'] = 2
    data.loc[[7,8],'Climate_zone'] = 3  
    data.loc[10,'Climate_zone'] = 4    
    result = gpd.sjoin(gdf, data[['Climate_zone', 'geometry']], how='left', predicate='intersects')
    sample = pd.merge(sample,result[['Lon_Lat','Climate_zone']], on='Lon_Lat', how='left')
    sample['Climate_zone'] = sample['Climate_zone'].ffill()
    # ++++++ Tif ++++++
    for v in ['LU_China','LU_World','SPAM_harv_R','SPAM_phys_R','SPAM_yield_R']:
        with rasterio.open(PATH+F'\\0_Database\\Database_Tiffs\\{v}.tif') as src:
            coords = zip(sample.Lon, sample.Lat) 
            sample_values = [val[0] for val in src.sample(coords)] 
        sample[v] = sample_values
        sample.loc[sample[v] == src.nodata, v] = np.nan
    sample['LU_China'] = sample['LU_China'].replace(12, 11)
    # ++++++ Select ++++++
    df = sample[sample['SPAM_phys_R']>100]
    soil = sample[(sample['SPAM_phys_R']>100) | (sample['LU_China']==11)]
    for region in [1,2,3,4,5]:
        print(f"Region{region} Sample {df[df['Region']==region].shape[0]} / {df.shape[0]}")
    for region in [1,2,3,4,5]:
        print(f"Region{region} Soil {soil[soil['Region']==region].shape[0]} / {soil.shape[0]}")
    df = df.sort_values(by=['Region','Lat','Lon'],ascending=[True, False, False])
    soil = soil.sort_values(by=['Region', 'Lat', 'Lon'], ascending=[True, False, False])
    display(df.head(10))
    display(df.shape)
    df.to_csv(PATH+'\\0_Database\\Samples_maize.csv', header=True, sep=',', index=False)
    soil.to_csv(PATH+'\\0_Database\\Samples_soil.csv', header=True, sep=',', index=False)
def Sample_to_tif():
    with rasterio.open(PATH+'\\0_Database\\Database_Tiffs\\LU_China.tif') as ref:
        meta = ref.meta.copy()
        transform = ref.transform
        width = ref.width
        height = ref.height
        crs = ref.crs
    # ++++++ Sample_soil ++++++
    df = pd.read_csv(PATH + '\\0_Database\\Samples_maize.csv', header=0)
    print(df.shape)
    points = gpd.points_from_xy(df.Lon, df.Lat)
    shapes = [(point, 1) for point in points]
    raster = rasterize(shapes,
                       out_shape=(height, width),
                       transform=transform,
                       fill=0,
                       dtype='uint8')
    meta.update({'dtype': 'uint8',
                 'count': 1,
                 'nodata': 0,
                 'driver': 'GTiff'})
    with rasterio.open(PATH + '\\0_Database\\Database_Tiffs\\Sample_maize.tif', 'w', **meta) as dst:
        dst.write(raster, 1)
    # ++++++ Sample_soil ++++++
    soil = pd.read_csv(PATH + '\\0_Database\\Samples_soil.csv', header=0)
    print(soil.shape)
    points = gpd.points_from_xy(soil.Lon, soil.Lat)
    shapes = [(point, 1) for point in points]
    raster = rasterize(shapes,
                       out_shape=(height, width),
                       transform=transform,
                       fill=0,
                       dtype='uint8')
    meta.update({'dtype': 'uint8',
                 'count': 1,
                 'nodata': 0,
                 'driver': 'GTiff'})
    with rasterio.open(PATH + '\\0_Database\\Database_Tiffs\\Sample_soil.tif', 'w', **meta) as dst:
        dst.write(raster, 1)



# ++++++++++++++++++++++++
if __name__ == '__main__':
    Samples()
if __name__ == '__main__':
    Sample_to_tif()