#%%
import joblib
import numpy as np
import pandas as pd
from Global_variables import PATH
from joblib import Parallel, delayed
from Global_variables import creat_file
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split


def Accuracy(model, x, y):
    y_pred = model.predict(x)
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r2 = 1 - (ss_res / ss_tot)
    rmse = np.sqrt(np.mean((y - y_pred) ** 2))
    return r2, rmse

_MC_DATA_CACHE = {}

def _load_mc_data(region):
    if region not in _MC_DATA_CACHE:
        df = pd.read_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\2_Tables\\Region{region}.csv", header=0)
        df.dropna(inplace=True)
        climatevar = ['maxt','radn','rain','sw','vpd']
        soilvar = ['SOC(%)','AN(ppm)','C/N','AP(ppm)','pH','CEC(cmol/kg)','Sand(%)','Silt(%)','Clay(%)','BD(g/cm3)','LL(mm/mm)','DUL(mm/mm)','SAT(mm/mm)','PAWC(mm)']
        _MC_DATA_CACHE[region] = {'x': df[climatevar+soilvar],'y': df['Eh_yield'].values,}
    return _MC_DATA_CACHE[region]

def MC_SingleFit(args):
    region, r = args
    data = _load_mc_data(region)
    x, y = data['x'], data['y']
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=r)
    model = RandomForestRegressor(random_state=23,
                                  n_estimators=200,
                                  max_depth=15,
                                  min_samples_leaf=10,
                                  max_features=0.4,
                                  n_jobs=1)
    model.fit(x_train, y_train)
    r2_train, rmse_train = Accuracy(model, x_train, y_train)
    r2_val,   rmse_val   = Accuracy(model, x_test,  y_test)
    save_dir = PATH + f"\\3_Chapter3_Soil_Simulation\\3.2_Replace_model\\1_model"
    creat_file(save_dir)
    joblib.dump((model, r2_train, rmse_train, r2_val, rmse_val),f"{save_dir}\\Region{region}_random{r}.pkl")
    return {'region': region,
            'random_state': r,
            'r2_train': r2_train,
            'rmse_train': rmse_train,
            'r2_val': r2_val,
            'rmse_val': rmse_val}

def MC_Run(region):
    _load_mc_data(region)
    task_list = [(region, r) for r in range(1, 101)]
    results = Parallel(n_jobs=-1, verbose=10)(delayed(MC_SingleFit)(task) for task in task_list)
    summary = pd.DataFrame(results)
    save_dir = PATH + f"\\3_Chapter3_Soil_Simulation\\3.2_Replace_model\\1_model"
    summary.to_csv(f"{save_dir}\\Region{region}_MC_summary.csv", index=False)
    r2_mean   = summary['r2_val'].mean()
    r2_std    = summary['r2_val'].std()
    rmse_mean = summary['rmse_val'].mean()
    rmse_std  = summary['rmse_val'].std()
    print(f"Region {region} Monte Carlo CV (100 runs):")
    print(f"  Validation R²   = {r2_mean:.4f} ± {r2_std:.4f}")
    print(f"  Validation RMSE = {rmse_mean:.4f} ± {rmse_std:.4f}")
    return summary


# ++++++++++++ Replace model fitting ++++++++++++
if __name__ == '__main__':
    for region in [1,2,3,4,5]:
        MC_Run(region)