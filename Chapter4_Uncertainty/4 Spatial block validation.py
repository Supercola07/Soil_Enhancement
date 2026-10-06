#%%
import gc
import heapq
import numpy as np
import pandas as pd
from Global_variables import PATH
from scipy.spatial import cKDTree
from IPython.display import display
from joblib import Parallel, delayed
from Global_variables import creat_file
from sklearn.ensemble import RandomForestRegressor


def Accuracy(model, x, y):
    y_pred = model.predict(x)
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r2 = 1 - (ss_res / ss_tot)
    rmse = np.sqrt(np.mean((y - y_pred) ** 2))
    nrmse = rmse / np.std(y) * 100
    return r2, rmse, nrmse
def get_SBV_ll(region, random, fract=0.2, plot=False):
    df = pd.read_csv(PATH+'\\0_Database\\Samples_maize.csv', header=0)
    df = df[df.Region==region][['Lon_Lat','Lon','Lat']].reset_index(drop=True)
    rng = np.random.RandomState(random)
    n_total = len(df)
    n_block = max(1, int(round(n_total * fract)))
    ids    = df['Lon_Lat'].to_numpy()
    coords = df[['Lon','Lat']].to_numpy()
    dlon = float(np.min(np.diff(np.sort(df['Lon'].unique()))))
    dlat = float(np.min(np.diff(np.sort(df['Lat'].unique()))))
    connect_r = np.hypot(dlon, dlat) * 1.2
    tree = cKDTree(coords)
    in_block = np.zeros(n_total, dtype=bool)
    n_selected = 0
    while n_selected < n_block:
        cand = np.flatnonzero(~in_block)
        seed = int(cand[rng.randint(cand.size)])
        in_block[seed] = True
        n_selected += 1
        centroid = coords[seed].copy()
        heap, pushed = [], {seed}
        for nb in tree.query_ball_point(coords[seed], r=connect_r):
            if not in_block[nb] and nb not in pushed:
                pushed.add(nb)
                heapq.heappush(heap, (np.hypot(coords[nb,0]-centroid[0],
                                               coords[nb,1]-centroid[1]), nb))
        while n_selected < n_block and heap:
            _, i = heapq.heappop(heap)
            if in_block[i]:
                continue
            in_block[i] = True
            n_selected += 1
            centroid = centroid + (coords[i] - centroid) / n_selected
            for nb in tree.query_ball_point(coords[i], r=connect_r):
                if not in_block[nb] and nb not in pushed:
                    pushed.add(nb)
                    heapq.heappush(heap, (np.hypot(coords[nb,0]-centroid[0],coords[nb,1]-centroid[1]), nb))
    block_lonlat = ids[in_block].tolist()
    rest_lonlat  = ids[~in_block].tolist()
    if plot:
        import matplotlib.pyplot as plt
        _, ax = plt.subplots(figsize=(6, 6))
        ax.scatter(df.loc[~in_block,'Lon'], df.loc[~in_block,'Lat'],
                   s=2, c='lightgray', label=f'rest ({1-fract:.0%})')
        ax.scatter(df.loc[in_block,'Lon'], df.loc[in_block,'Lat'],
                   s=6, c='C3', label=f'block ({fract:.0%})')
        ax.set_aspect('equal')
        ax.set_title(f'Spatial block, region={region}, seed={random}')
        ax.legend()
        plt.show()
    return block_lonlat, rest_lonlat
def get_SBV_tables(region, random, fract=0.2):
    df = pd.read_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\2_Tables\\Region{region}.csv", header=0)
    df.dropna(inplace=True)
    V_ll,C_ll = get_SBV_ll(region, random, fract=fract)
    df_validation = df[df['Lon_Lat'].isin(V_ll)].copy()
    df_calibration = df[df['Lon_Lat'].isin(C_ll)].copy()
    climatevar = ['maxt','radn','rain','sw','vpd']
    soilvar = ['SOC(%)','AN(ppm)','C/N','AP(ppm)','pH','CEC(cmol/kg)','Sand(%)','Silt(%)','Clay(%)','BD(g/cm3)','LL(mm/mm)','DUL(mm/mm)','SAT(mm/mm)','PAWC(mm)']
    x_train = df_calibration[climatevar+soilvar]
    y_train = df_calibration['Eh_yield'].values
    x_test  = df_validation[climatevar+soilvar]
    y_test  = df_validation['Eh_yield'].values
    return x_train,y_train,x_test,y_test
def Fit(region, random, fract=0.1):
    x_train,y_train,x_test,y_test = get_SBV_tables(region, random, fract=fract)
    model = RandomForestRegressor(random_state=random,
                                  n_estimators=200,
                                  max_depth=10,
                                  min_samples_leaf=10,
                                  max_features=0.4,
                                  n_jobs=1)
    model.fit(x_train, y_train)
    r2_train, rmse_train, nrmse_train = Accuracy(model, x_train, y_train)
    l_c = {'R2':np.round(r2_train,3),'RMSE':np.round(rmse_train,1),'nRMSE':np.round(nrmse_train,1)}
    r2_val, rmse_val, nrmse_val = Accuracy(model, x_test,  y_test)
    l_v = {'R2':np.round(r2_val,3),'RMSE':np.round(rmse_val,1),'nRMSE':np.round(nrmse_val,1)}
    return x_train.shape[0],x_test.shape[0],l_c,l_v
def Single_fit_result(region, random, fract=0.2):
    shape1, shape2, l_c, l_v = Fit(region=region, random=random, fract=fract)
    disk = {'Samples_Train': shape1,
            'R2_Train': l_c['R2'],
            'RMSE_Train': l_c['RMSE'],
            'nRMSE_Train': l_c['nRMSE'],
            'Samples_Test': shape2,
            'R2_Test': l_v['R2'],
            'RMSE_Test': l_v['RMSE'],
            'nRMSE_Test': l_v['nRMSE']}
    return disk
def Result(region):
    fract = 0.2
    randoms = list(range(0, 1000))
    cols = ['Samples_Train','R2_Train','RMSE_Train','nRMSE_Train',
            'Samples_Test','R2_Test','RMSE_Test','nRMSE_Test']
    rows = Parallel(n_jobs=40, backend='loky', verbose=10)(
        delayed(Single_fit_result)(region=region, random=r, fract=fract) for r in randoms
    )
    df = pd.DataFrame(rows, index=randoms, columns=cols)
    df['Random'] = randoms
    df = df[['Random']+cols]
    df.to_csv(PATH+ f'\\4_Chapter4_Uncertainty\\5_Spatial_block_validation\\Region{region}.csv', index=False)
def Table_r2_rmse():
    df = pd.DataFrame(index=[1,2,3,4,5],columns=['Region','R2_C_mean','R2_C_std','R2_V_mean','R2_V_std','RMSE_C_mean','RMSE_C_std','RMSE_V_mean','RMSE_V_std'])
    df['Region']=[1,2,3,4,5]
    for region in [1,2,3,4,5]:
        data = pd.read_csv(PATH+ f'\\4_Chapter4_Uncertainty\\5_Spatial_block_validation\\Region{region}.csv', header=0)
        r2_c = data['R2_Train'].values
        r2_v = data['R2_Test'].values
        rmse_c = data['RMSE_Train'].values/1000
        rmse_v = data['RMSE_Test'].values/1000
        df.loc[region,'R2_C_mean'] = round(np.mean(r2_c),2)
        df.loc[region,'R2_C_std'] = round(np.std(r2_c),4)
        df.loc[region,'R2_V_mean'] = round(np.mean(r2_v),2)
        df.loc[region,'R2_V_std'] = round(np.std(r2_v),4)
        df.loc[region,'RMSE_C_mean'] = round(np.mean(rmse_c),2)
        df.loc[region,'RMSE_C_std'] = round(np.std(rmse_c),4)
        df.loc[region,'RMSE_V_mean'] = round(np.mean(rmse_v),2)
        df.loc[region,'RMSE_V_std'] = round(np.std(rmse_v),4)
    df = df.T
    display(df)



# ++++++++++++ Spatial Block Validation ++++++++++++
if __name__ == '__main__':
    creat_file(PATH + f'\\4_Chapter4_Uncertainty\\5_Spatial_block_validation')
    for region in [1,2,3,4,5]:
        Result(region)
    gc.collect()


# +++++++++++ R2 RMSE +++++++++++
if __name__ == '__main__':
    Table_r2_rmse()