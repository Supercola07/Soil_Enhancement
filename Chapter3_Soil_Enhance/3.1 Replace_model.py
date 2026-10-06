#%%
import gc
import joblib
import numpy as np
import pandas as pd
from Global_variables import PATH
from Global_variables import creat_file
from sklearn.model_selection import KFold
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import cross_val_score



def Accuracy(model, x, y):
    y_pred = model.predict(x)
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r2 = 1 - (ss_res / ss_tot)
    return r2
def R2_cv(model, x, y):
    cv = KFold(n_splits=5, shuffle=True, random_state=1)
    r2 = round(cross_val_score(model, x, y, cv=cv).mean(), 4)
    rmse = round(-cross_val_score(model, x, y, cv=cv, scoring='neg_root_mean_squared_error').mean(), 4)
    return r2, rmse
def Importances(model,x):
    dataset = pd.DataFrame(list(model.feature_importances_))
    dataset.index = list(x.columns)
    dataset.columns = ['importances']
    dataset.sort_values(by='importances', inplace=True, ascending=False)
    dataset.reset_index(inplace=True, drop=False)
    return dataset
def Fitting(region):
    df = pd.read_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\2_Tables\\Region{region}.csv", header=0)
    df.dropna(inplace=True)
    climatevar = ['maxt','radn','rain','sw','vpd']
    soilvar = ['SOC(%)','AN(ppm)','C/N','AP(ppm)','pH','CEC(cmol/kg)','Sand(%)','Silt(%)','Clay(%)',
               'BD(g/cm3)','LL(mm/mm)','DUL(mm/mm)','SAT(mm/mm)','PAWC(mm)']
    x = df[climatevar+soilvar]
    y = df['Eh_yield'].values
    model = RandomForestRegressor(random_state=23,
                                  n_estimators=200, 
                                  max_depth=15,  
                                  min_samples_leaf=10, 
                                  max_features=0.4,  
                                  n_jobs=-1) 
    model.fit(x, y)
    r2 = Accuracy(model,x, y)
    importance = Importances(model, x)
    importance['R2'] = r2
    importance['Region'] = region
    print(importance)
    creat_file(PATH + f"\\3_Chapter3_Soil_Simulation\\3.1_Replace_model\\1_model")
    joblib.dump((model,importance), PATH + f"\\3_Chapter3_Soil_Simulation\\3.1_Replace_model\\1_model\\Region{region}.pkl")
def Predict(region):
    # base dataframe
    df = pd.read_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\2_Tables\\Region{region}.csv", header=0)
    df.dropna(inplace=True)
    df = df.groupby('Lon_Lat').mean(numeric_only=True)
    df = df[['Region','yield','maxt','mint','radn','rain','pets','sw','vpd']]
    df.reset_index(inplace=True,drop=False)
    lonlats = df['Lon_Lat'].values
    df.index = lonlats
    # soil
    sample_soil = pd.read_csv(PATH + f"\\0_Database\\Samples_soil.csv",header=0)
    sample_soil = sample_soil[sample_soil['Region']==region]
    total_soil_ll = sample_soil['Lon_Lat'].values
    climatevar = ['maxt', 'radn', 'rain', 'sw', 'vpd']
    soilvar = ['SOC(%)','AN(ppm)','C/N','AP(ppm)','pH','CEC(cmol/kg)','Sand(%)','Silt(%)','Clay(%)',
               'BD(g/cm3)','LL(mm/mm)','DUL(mm/mm)','SAT(mm/mm)','PAWC(mm)']
    soil_1m = pd.read_csv(f'D:\\APSIM_Database_0.1deg\\0.Samples\\Soil_Tiffs\\Sum_1m.csv',header=0)
    soil_1m['Soil_ll'] = soil_1m['Lon_Lat']
    soil_1m = soil_1m[['Soil_ll'] + soilvar]
    soil = soil_1m[soil_1m['Soil_ll'].isin(total_soil_ll)]
    # model
    model,_ = joblib.load(PATH + f"\\3_Chapter3_Soil_Simulation\\3.1_Replace_model\\1_model\\Region{region}.pkl")
    for i in lonlats:
        try:
            d = soil_1m[soil_1m['Soil_ll']==i]
            soc,pawc,bd = d['SOC(%)'].values[0],d['PAWC(mm)'].values[0],d['BD(g/cm3)'].values[0]
            data = soil[(soil['SOC(%)'] >= soc) & (soil['PAWC(mm)'] >= pawc) & (soil['BD(g/cm3)'] >= bd)].copy()
            data['maxt'] = df.loc[i,'maxt']
            data['radn'] = df.loc[i,'radn']
            data['rain'] = df.loc[i,'rain']
            data['sw'] = df.loc[i,'sw']
            data['vpd'] = df.loc[i,'vpd']
            x = data[climatevar+soilvar]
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
        print(f'finished_Region{region}_{i}')
    df.to_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\3.1_Replace_model\\2_Predict\\Region{region}.csv", header=True, sep=',',index=False)



# ++++++++++++ Replace model fitting ++++++++++++
if __name__ == '__main__':
    for region in [1,2,3,4,5]:
        Fitting(region)



# ++++++++++++ Replace model predict ++++++++++++
if __name__ == '__main__':
    for region in [1,2,3,4,5]:
        Predict(region)
    gc.collect()
