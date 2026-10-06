#%%
import rasterio
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from Global_variables import PATH
from IPython.display import display
from Global_variables import creat_file
from rasterio.transform import from_origin
plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 6


def Spatial_vars(var,col):
    df = pd.read_csv(PATH + f'\\3_Chapter3_Soil_Simulation\\6_Drought_Tables\\{var}.csv',header=0)
    res = 0.1
    lon_min, lon_max = df['Lon'].min(), df['Lon'].max()
    lat_min, lat_max = df['Lat'].min(), df['Lat'].max()
    cols = int(round((lon_max - lon_min) / res)) + 1
    rows = int(round((lat_max - lat_min) / res)) + 1
    transform = from_origin(lon_min - res / 2, lat_max + res / 2, res, res)
    row_indices = np.round((lat_max - df['Lat'].values) / res).astype(int)
    col_indices = np.round((df['Lon'].values - lon_min) / res).astype(int)
    dtype = 'float32'
    nodata_val =  np.nan
    grid_data = np.full((rows, cols), nodata_val, dtype=dtype)
    grid_data[row_indices, col_indices] = df[col].values
    creat_file(PATH + f'\\Figures\\Fig.S Spatial_map\\Plot_spatial_vars')
    with rasterio.open(PATH+f'\\Figures\\Fig.S Spatial_map\\Plot_spatial_vars\\{var}_{col}.tif',
                       'w',
                       driver='GTiff',
                       height=rows,
                       width=cols,
                       count=1,
                       dtype='float32',
                       crs='EPSG:4326',
                       transform=transform,
                       nodata=nodata_val) as new_dataset:
        new_dataset.write(grid_data, 1)
    print(f'finished_{var}_{col}')
def Spatial_vars_delta(var,col):
    df = pd.read_csv(PATH + f'\\3_Chapter3_Soil_Simulation\\6_Drought_Tables\\{var}_delta.csv',header=0)
    res = 0.1
    lon_min, lon_max = df['Lon'].min(), df['Lon'].max()
    lat_min, lat_max = df['Lat'].min(), df['Lat'].max()
    cols = int(round((lon_max - lon_min) / res)) + 1
    rows = int(round((lat_max - lat_min) / res)) + 1
    transform = from_origin(lon_min - res / 2, lat_max + res / 2, res, res)
    row_indices = np.round((lat_max - df['Lat'].values) / res).astype(int)
    col_indices = np.round((df['Lon'].values - lon_min) / res).astype(int)
    dtype = 'float32'
    nodata_val =  np.nan
    grid_data = np.full((rows, cols), nodata_val, dtype=dtype)
    grid_data[row_indices, col_indices] = df[col].values
    creat_file(PATH + f'\\Figures\\Fig.S Spatial_map\\Plot_spatial_vars_delta')
    with rasterio.open(PATH+f'\\Figures\\Fig.S Spatial_map\\Plot_spatial_vars_delta\\{var}_{col}.tif',
                       'w',
                       driver='GTiff',
                       height=rows,
                       width=cols,
                       count=1,
                       dtype='float32',
                       crs='EPSG:4326',
                       transform=transform,
                       nodata=nodata_val) as new_dataset:
        new_dataset.write(grid_data, 1)
    print(f'finished_{var}_{col}')
def Spatial_Soil(name,var):
    df = pd.read_csv(PATH + f'\\3_Chapter3_Soil_Simulation\\6_Drought_Tables\\Soil_{name}.csv',header=0)
    res = 0.1
    lon_min, lon_max = df['Lon'].min(), df['Lon'].max()
    lat_min, lat_max = df['Lat'].min(), df['Lat'].max()
    cols = int(round((lon_max - lon_min) / res)) + 1
    rows = int(round((lat_max - lat_min) / res)) + 1
    transform = from_origin(lon_min - res / 2, lat_max + res / 2, res, res)
    row_indices = np.round((lat_max - df['Lat'].values) / res).astype(int)
    col_indices = np.round((df['Lon'].values - lon_min) / res).astype(int)
    dtype = 'float32'
    nodata_val =  np.nan
    grid_data = np.full((rows, cols), nodata_val, dtype=dtype)
    grid_data[row_indices, col_indices] = df[var].values
    text = {'original':'Original','eh':'Eh','delta':'Delta'}
    creat_file(PATH+f'\\Figures\\Fig.S Spatial_map\\Plot_spatial_soil')
    with rasterio.open(PATH+f'\\Figures\\Fig.S Spatial_map\\Plot_spatial_soil\\{text[name]}_{var}.tif',
                       'w',
                       driver='GTiff',
                       height=rows,
                       width=cols,
                       count=1,
                       dtype='float32',
                       crs='EPSG:4326',
                       transform=transform,
                       nodata=nodata_val) as new_dataset:
        new_dataset.write(grid_data, 1)
    print(f'finished_{text[name]}_{var}')
def Spatial_Soil_texture():
    '''
    Texture             Texture_Code
    Silty clay          12
    Clay                13
    Loam                21
    Clay loam           22
    Silty clay loam     23
    Sandy loam          31
    Loamy sand          32
    Sand                33
    Sandy clay loam     34
    '''
    df = pd.read_csv(PATH + f"\\0_Database\\Samples_soil.csv", header=0)
    df = df[['Lon_Lat','Lon','Lat']]
    soil = pd.read_csv(f'D:\\APSIM_Database_0.1deg\\0.Samples\\Soil_Tiffs\\Sum_1m.csv', header=0)
    soil = soil[['Lon_Lat','Texture','Texture_Code']]
    df = pd.merge(df, soil, on='Lon_Lat', how='left')
    display(df.head(10))
    res = 0.1
    lon_min, lon_max = df['Lon'].min(), df['Lon'].max()
    lat_min, lat_max = df['Lat'].min(), df['Lat'].max()
    cols = int(round((lon_max - lon_min) / res)) + 1
    rows = int(round((lat_max - lat_min) / res)) + 1
    transform = from_origin(lon_min - res / 2, lat_max + res / 2, res, res)
    row_indices = np.round((lat_max - df['Lat'].values) / res).astype(int)
    col_indices = np.round((df['Lon'].values - lon_min) / res).astype(int)
    dtype = 'float32'
    nodata_val =  np.nan
    grid_data = np.full((rows, cols), nodata_val, dtype=dtype)
    grid_data[row_indices, col_indices] = df['Texture_Code'].values
    with rasterio.open(PATH+f'\\Figures\\Fig.S Spatial_map\\Plot_spatial_soil\\Original_Texture.tif',
                       'w',
                       driver='GTiff',
                       height=rows,
                       width=cols,
                       count=1,
                       dtype='float32',
                       crs='EPSG:4326',
                       transform=transform,
                       nodata=nodata_val) as new_dataset:
        new_dataset.write(grid_data, 1)
    print(f'finished_Original_Texture')
def Spatial_Uncertainty(scenario):
    creat_file(PATH + f'\\Figures\\Fig.S Spatial_map\\Plot_spatial_uncertainty')
    df = pd.read_csv(PATH + f"\\4_Chapter4_Uncertainty\\4_Tables\\{scenario}.csv", header=0)
    for v in ['eh','min','q5','q95','max']:
        df[f'{scenario}_{v}'] = df[f'{scenario}_{v}'] - df[f'{scenario}_ol']
    res = 0.1
    lon_min, lon_max = df['Lon'].min(), df['Lon'].max()
    lat_min, lat_max = df['Lat'].min(), df['Lat'].max()
    cols = int(round((lon_max - lon_min) / res)) + 1
    rows = int(round((lat_max - lat_min) / res)) + 1
    transform = from_origin(lon_min - res / 2, lat_max + res / 2, res, res)
    row_indices = np.round((lat_max - df['Lat'].values) / res).astype(int)
    col_indices = np.round((df['Lon'].values - lon_min) / res).astype(int)
    dtype = 'float32'
    nodata_val =  np.nan
    for v in ['ol','eh','min','q5','q95','max']:
            grid_data = np.full((rows, cols), nodata_val, dtype=dtype)
            grid_data[row_indices, col_indices] = df[f'{scenario}_{v}'].values
            with rasterio.open(PATH+f'\\Figures\\Fig.S Spatial_map\\Plot_spatial_uncertainty\\{scenario}_{v}.tif',
                               'w',
                               driver='GTiff',
                               height=rows,
                               width=cols,
                               count=1,
                               dtype='float32',
                               crs='EPSG:4326',
                               transform=transform,
                               nodata=nodata_val) as new_dataset:
                new_dataset.write(grid_data, 1)
            print(f'finished_{scenario}_{v}')
def Spatial_Fig4():
    df = pd.read_csv(PATH + f"\\5_Chapter5_Driving\\2_PCA_revise\\Dominant.csv", header=0)
    maps = [1,2,3,4,5,6,7,8,9,10,11,12,13,14]
    vars = ['SOC','AN','AP','pH','CEC','Sand','Silt','Clay','BD','LL','DUL','SAT','KS','PAWC']
    df['Dominant_idx'] = df['Dominant_soil'].map(dict(zip(vars, maps)))
    df = df[['Lon_Lat','Lon','Lat','Region','Dominant_soil','Dominant_idx']]
    display(df.head(10))
    res = 0.1
    lon_min, lon_max = df['Lon'].min(), df['Lon'].max()
    lat_min, lat_max = df['Lat'].min(), df['Lat'].max()
    cols = int(round((lon_max - lon_min) / res)) + 1
    rows = int(round((lat_max - lat_min) / res)) + 1
    transform = from_origin(lon_min - res / 2, lat_max + res / 2, res, res)
    row_indices = np.round((lat_max - df['Lat'].values) / res).astype(int)
    col_indices = np.round((df['Lon'].values - lon_min) / res).astype(int)
    dtype = 'float32'
    nodata_val =  np.nan
    grid_data = np.full((rows, cols), nodata_val, dtype=dtype)
    grid_data[row_indices, col_indices] = df['Dominant_idx'].values
    creat_file(PATH+f'\\Figures\\Fig.S Spatial_map\\Plot_Fig.3')
    with rasterio.open(PATH+f'\\Figures\\Fig.S Spatial_map\\Plot_Fig.3\\Fig.3_spatial.tif',
                       'w',
                       driver='GTiff',
                       height=rows,
                       width=cols,
                       count=1,
                       dtype='float32',
                       crs='EPSG:4326',
                       transform=transform,
                       nodata=nodata_val) as new_dataset:
        new_dataset.write(grid_data, 1)


# ++++++++++++ Spatial Maps for climate & yield ++++++++++++
if __name__ == '__main__':
    cols = ['ed_ol','ed_eh','sd_ol','sd_eh','normal_ol','normal_eh',
            'drought_ol','drought_eh','no_ol','no_eh','all_ol','all_eh']
    for v in ['yield','gp','maxt','mint','radn','rain','pet','pets','sw','vpd']:
        for col in cols:
            Spatial_vars(v,col)
if __name__ == '__main__':
    cols = ['ed','sd','normal','drought','no','all']
    for v in ['yield','gp','maxt','mint','radn','rain','pet','pets','sw','vpd']:
        for col in cols:
            Spatial_vars_delta(v,col)


# ++++++++++++ Spatial Maps soil ++++++++++++
if __name__ == '__main__':
    soilvars = ['SOC','TN','AN','CN','TP','AP','pH','CEC','Sand','Silt','Clay','BD','LL','DUL','SAT','KS','PAWC']
    for name in ['original','eh','delta']:
        for v in soilvars:
            Spatial_Soil(name,v)
if __name__ == '__main__':
    Spatial_Soil_texture()


# ++++++++++++ Spatial Maps Uncertainty ++++++++++++
if __name__ == '__main__':
    for v in ['ed','sd','no']:
        Spatial_Uncertainty(v)


# ++++++++++++ Spatial Fig.4 ++++++++++++
if __name__ == '__main__':
    Spatial_Fig4()