#%%
import os
import joblib
import numpy as np
import pandas as pd
from collections import Counter
from Global_variables import PATH
from joblib import Parallel, delayed
from Global_variables import creat_file


def Predict(region, r):
    df = pd.read_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\2_Tables\\Region{region}.csv", header=0)
    df.dropna(inplace=True)
    df = df.groupby('Lon_Lat').mean(numeric_only=True)
    df = df[['Region','yield','maxt','mint','radn','rain','pets','sw','vpd']]
    df.reset_index(inplace=True, drop=False)
    lonlats = df['Lon_Lat'].values
    df.index = lonlats
    sample_soil = pd.read_csv(PATH + f"\\0_Database\\Samples_soil.csv", header=0)
    sample_soil = sample_soil[sample_soil['Region'] == region]
    total_soil_ll = sample_soil['Lon_Lat'].values
    climatevar = ['maxt', 'radn', 'rain', 'sw', 'vpd']
    soilvar = ['SOC(%)','AN(ppm)','C/N','AP(ppm)','pH','CEC(cmol/kg)','Sand(%)','Silt(%)','Clay(%)',
               'BD(g/cm3)','LL(mm/mm)','DUL(mm/mm)','SAT(mm/mm)','PAWC(mm)']
    soil_1m = pd.read_csv(f'D:\\APSIM_Database_0.1deg\\0.Samples\\Soil_Tiffs\\Sum_1m.csv', header=0)
    soil_1m['Soil_ll'] = soil_1m['Lon_Lat']
    soil_1m = soil_1m[['Soil_ll'] + soilvar]
    soil = soil_1m[soil_1m['Soil_ll'].isin(total_soil_ll)]
    model, _, _, _, _ = joblib.load(PATH + f"\\3_Chapter3_Soil_Simulation\\3.2_Replace_model\\1_model\\Region{region}_random{r}.pkl")
    for idx, i in enumerate(lonlats, 1):
        try:
            d = soil_1m[soil_1m['Soil_ll'] == i]
            data = soil.copy()
            data['maxt'] = df.loc[i, 'maxt']
            data['radn'] = df.loc[i, 'radn']
            data['rain'] = df.loc[i, 'rain']
            data['sw']   = df.loc[i, 'sw']
            data['vpd']  = df.loc[i, 'vpd']
            x = data[climatevar + soilvar]
            data['RF_yield'] = model.predict(x)
            max_index = data['RF_yield'].idxmax()
            soil_ll = data.loc[max_index, 'Soil_ll']
            df.loc[i, 'RF_SoilID'] = soil_ll
            rf_yield = data.loc[max_index, 'RF_yield']
            rf_yield_delta = rf_yield - df.loc[i, 'yield']
            df.loc[i, 'RF_yield_delta'] = rf_yield_delta
            df.loc[i, 'RF_yield'] = rf_yield
        except:
            pass
    save_dir = PATH + f"\\3_Chapter3_Soil_Simulation\\3.2_Replace_model\\2_Predict\\Region{region}"
    creat_file(save_dir)
    df.to_csv(f"{save_dir}\\random{r}.csv", header=True, sep=',', index=False)


def MC_Predict(region):
    Parallel(n_jobs=50, verbose=10)(delayed(Predict)(region, r) for r in range(1, 101))


def MC_Aggregate(region):
    csv_dir = PATH + f"\\3_Chapter3_Soil_Simulation\\3.2_Replace_model\\2_Predict\\Region{region}"
    csv_files = [f for f in os.listdir(csv_dir) if f.endswith('.csv')]
    if len(csv_files) == 0:
        print(f"Region{region}: no CSV files found in {csv_dir}")
        return
    base = pd.read_csv(f"{csv_dir}\\{csv_files[0]}")
    soil_records = {} 
    for f in csv_files:
        df_run = pd.read_csv(f"{csv_dir}\\{f}")
        for _, row in df_run.iterrows():
            ll = row['Lon_Lat']
            if pd.isna(row.get('RF_SoilID', np.nan)):
                continue
            if ll not in soil_records:
                soil_records[ll] = []
            soil_records[ll].append((row['RF_SoilID'], row.get('RF_yield', np.nan)))
    for ll in base['Lon_Lat']:
        records = soil_records.get(ll, [])
        if len(records) == 0:
            continue
        soils = [s for s, _ in records]
        mode_soil, vote_count = Counter(soils).most_common(1)[0]
        mode_yields = [y for s, y in records if s == mode_soil]
        mean_yield = np.mean(mode_yields) if mode_yields else np.nan
        mask = base['Lon_Lat'] == ll
        base.loc[mask, 'RF_SoilID']      = mode_soil
        base.loc[mask, 'RF_votes']       = vote_count
        base.loc[mask, 'RF_yield']       = mean_yield
        base.loc[mask, 'RF_yield_delta'] = mean_yield - base.loc[mask, 'yield'].values[0]
    out_path = PATH + f"\\3_Chapter3_Soil_Simulation\\3.2_Replace_model\\2_Predict\\Region{region}.csv"
    base.to_csv(out_path, header=True, sep=',', index=False)
    print(f"Region {region} aggregated. "
          f"Mean votes = {base['RF_votes'].mean():.1f}/100, "
          f"Mean yield delta = {base['RF_yield_delta'].mean():.2f}")


# ++++++++++++++++++++++++
if __name__ == '__main__':
    for region in [1,2,3,4,5]:
        MC_Predict(region)


# ++++++++++++++++++++++++
if __name__ == '__main__':
    for region in [1,2,3,4,5]:
        MC_Aggregate(region)
