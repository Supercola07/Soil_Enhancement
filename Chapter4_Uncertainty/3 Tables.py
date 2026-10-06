#%%
import joblib
import numpy as np
import pandas as pd
from Global_variables import PATH
from IPython.display import display
from Global_variables import creat_file



def _get_data(lonlat, soil_ll, region):
    data = pd.read_csv(PATH + f'\\2_Chapter2_Tables\\1_Station\\{lonlat}.csv', header=0)
    df = data[['year', 'drought', 'yield']].copy()
    try:
        eh = pd.read_csv(PATH + f'\\3_Chapter3_Soil_Simulation\\4_Simulation\\{lonlat}_SoilID_{soil_ll}.out', skiprows=[0, 1, 3], sep=r'\s+', header=0)
    except:
        try:
            eh = pd.read_csv(PATH + f'\\3_Chapter3_Soil_Simulation\\2_Simulation\\Region{region}\\{lonlat}_SoilID_{soil_ll}.out', skiprows=[0, 1, 3], sep=r'\s+', header=0)
        except:
            eh = data.copy()
    df['best_soil'] = eh['yield']
    return df
def _process_one(i, region, best_soil, samples):
    d = _get_data(i, best_soil, region)
    for s in samples:
        try:
            out = pd.read_csv(PATH + f'\\4_Chapter4_Uncertainty\\2_Simulation\\{i}_SoilID_{s}.out', skiprows=[0, 1, 3], sep=r'\s+', header=0)
        except:
            out = pd.read_csv(PATH + f'\\4_Chapter4_Uncertainty\\2_Simulation1\\{i}_SoilID_{s}.out', skiprows=[0, 1, 3], sep=r'\s+', header=0)
        d[s] = out['yield']
    d.to_csv(PATH + f'\\4_Chapter4_Uncertainty\\3_Station_Table\\{i}.csv', header=True, sep=',', index=False)
    return i
def Station_Table():
    df = pd.read_csv(PATH + f'\\3_Chapter3_Soil_Simulation\\5_Soil_enhance_Tables\\Sum.csv', header=0)
    lonlats = df['Lon_Lat'].values
    df.index = lonlats
    l = joblib.load(PATH + f"\\4_Chapter4_Uncertainty\\1_Uncertainty\\Sum.pkl")
    creat_file(PATH + f'\\4_Chapter4_Uncertainty\\3_Station_Table')
    tasks = []
    for i in lonlats:
        region = df.loc[i, 'Region']
        best_soil = df.loc[i, 'Eh_SoilID']
        samples = l[i]
        tasks.append((i, region, best_soil, samples))
    joblib.Parallel(n_jobs=40, backend='loky', verbose=10)(
        joblib.delayed(_process_one)(i, region, best_soil, samples)
        for i, region, best_soil, samples in tasks
    )
def Uncertainty_Table(scenario):
    df = pd.read_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\6_Drought_Tables\\yield.csv", header=0)
    df = df[['Lon_Lat','Lon','Lat','Region','Eh_SoilID',f'{scenario}_ol',f'{scenario}_eh']].copy()
    lonlats = df['Lon_Lat'].values
    df.index = lonlats
    cond_map = {'ed':      lambda d: d == 2,
                'sd':      lambda d: d == 1,
                'normal':  lambda d: d == 0,
                'drought': lambda d: d.isin([1, 2]),
                'no':      lambda d: ~d.isin([1, 2]),
                'all':     lambda d: [True] * len(d),}
    cond = cond_map[scenario]
    creat_file(PATH + f'\\4_Chapter4_Uncertainty\\4_Tables')
    n_total = len(lonlats)
    for idx, i in enumerate(lonlats):
        try:
            d = pd.read_csv(PATH + f'\\4_Chapter4_Uncertainty\\3_Station_Table\\{i}.csv', header=0)
            mask = cond(d['drought'])
            d_filtered = d[mask]
            soil_cols = d.columns[d.columns.get_loc('best_soil'):]
            soil_means = d_filtered[soil_cols].mean(numeric_only=True).values
            df.loc[i, f'{scenario}_min'] = np.nanmin(soil_means)
            df.loc[i, f'{scenario}_q5']  = np.nanquantile(soil_means, 0.05)
            df.loc[i, f'{scenario}_q95'] = np.nanquantile(soil_means, 0.95)
            df.loc[i, f'{scenario}_max'] = np.nanmax(soil_means)
        except:
            pass
        print(f'Finished {scenario}  {idx+1}/{n_total}')
    df.to_csv(PATH + f"\\4_Chapter4_Uncertainty\\4_Tables\\{scenario}.csv", header=True, sep=',', index=False)
    display(df.head(10))



# ++++++++++++++++++++++++
if __name__ == '__main__':
    Station_Table()


# ++++++++++++++++++++++++
if __name__ == '__main__':
    tasks = ['ed', 'sd', 'normal', 'drought', 'no', 'all']
    joblib.Parallel(n_jobs=6, backend='loky', verbose=10)(
        joblib.delayed(Uncertainty_Table)(s)
        for s in tasks
    )