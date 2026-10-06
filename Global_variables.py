import os
import pandas as pd



PATH = 'F:\\Article_Soil_Enhancement'


def creat_file(filepath):
    if not os.path.exists(filepath):
        os.makedirs(filepath)
    else:
        pass

def LonLats(region=None):
    data = pd.read_csv(PATH+'\\0_Database\\Samples_maize.csv', header=0)
    if region is None:
        pass
    elif isinstance(region, list):
        data = data[data.Region.isin(region)]
    else:
        data = data[data.Region==region]
    lonlats = data['Lon_Lat'].values.tolist()
    return lonlats
