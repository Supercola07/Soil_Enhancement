#%%
import gc
import joblib
import warnings
import numpy as np
import pandas as pd
from scipy.stats import norm
from scipy.stats import rankdata
from Global_variables import PATH
from Global_variables import LonLats
from Global_variables import creat_file



def drought(df):
    def SI_ecdf(values):
        n = len(values)
        ranks = rankdata(values, method='average')
        cdf = (ranks - 0.44) / (n + 0.12)
        si = norm.ppf(cdf)
        return si

    # +++++ SPEI +++++
    d = df.copy()
    d['delta'] = d['rain']-d['pets']
    df['SPEIs'] = SI_ecdf(d['delta'])
    return df
def Station_Table(lonlat):
    df = pd.read_csv(PATH + f'\\2_Chapter2_Simulation\\{lonlat}.out',skiprows=[0,1,3],sep=r'\s+',header=0)
    years = df.year.values
    df.index = years
    for v in ['maxt','mint','radn','sw','vpd']:
        df[f'{v}_mean'] = df[f'{v}_mean']/df['DaysAfterSowing']
    columns = ['gp','hav_day','year','hav_date','biomass','yield','stage','final_stage',
               'maxt','mint','radn','rain','pet','pets','sw','vpd','runoff','leafno']
    df.columns = columns
    df = df.replace(['-nan(ind)', 'inf', np.inf, -np.inf], np.nan)
    # +++ SPEI +++
    d = drought(df.dropna().copy())
    df['SPEIs'] = d['SPEIs']
    # +++ Select Drought year +++
    var = 'SPEIs'
    indexs0 = df[(df[var]<0.5)&(df[var]>-0.5)].index
    indexs1 = df[(df[var]<=-0.5)&(df[var]>-1.5)].index
    indexs2 = df[(df[var]<=-1.5)].index
    df.loc[indexs0,f'drought'] = 0
    df.loc[indexs1,f'drought'] = 1
    df.loc[indexs2,f'drought'] = 2
    df.to_csv(PATH +f'\\2_Chapter2_Tables\\1_Station\\{lonlat}.csv', header=True, sep=',',index=False)
    del df,years,d
    print(f'finished_{lonlat}')
def Sum_Table(var):
    df = pd.read_csv(PATH + f'\\0_Database\\Samples_maize.csv',header=0)
    df = df[['Lon_Lat','Lon','Lat','Region']]
    lonlats = df['Lon_Lat'].values
    df.index = lonlats
    df['Mean'] = np.nan
    years = [str(y) for y in range(1980,2025)]
    for i in lonlats:
        try:
            data = pd.read_csv(PATH +f'\\2_Chapter2_Tables\\1_Station\\{i}.csv',header=0)
            values = data[var].values
            mean_hist = np.nanmean(values)
            df.loc[i, years] = values
            df.loc[i, 'Mean'] = mean_hist
        except:pass
        print(f'finished_{var}_{i}')
    df.to_csv(PATH +f'\\2_Chapter2_Tables\\2_Sum\\{var}.csv', header=True, sep=',',index=False)
def Table_drought(var):
    drought = pd.read_csv(PATH + f'\\2_Chapter2_Tables\\2_Sum\\drought.csv', header=0)
    lonlats = drought['Lon_Lat'].values
    drought.index = lonlats
    data = pd.read_csv(PATH + f'\\2_Chapter2_Tables\\2_Sum\\{var}.csv', header=0)
    data.index = lonlats
    df = drought[['Lon_Lat','Lon','Lat','Region']].copy()
    for i in lonlats:
        values = drought.loc[i, '1980':'2024']
        col_ed   = values.loc[lambda x: x == 2].index
        col_sd   = values.loc[lambda x: x == 1].index
        col_norm = values.loc[lambda x: x == 0].index
        col_drt  = values.loc[lambda x: (x == 1) | (x == 2)].index
        col_no   = values.loc[lambda x: (x != 1) & (x != 2)].index
        col_mean = values.index
        # +++ values +++
        ed   = {int(y): data.at[i, y] for y in col_ed  }
        sd   = {int(y): data.at[i, y] for y in col_sd  }
        norm = {int(y): data.at[i, y] for y in col_norm}
        drt  = {int(y): data.at[i, y] for y in col_drt }
        no   = {int(y): data.at[i, y] for y in col_no  }
        mean = {int(y): data.at[i, y] for y in col_mean}
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", category=RuntimeWarning)
            df.loc[i,f'ed'     ] = np.nanmean(list(ed.values())  )
            df.loc[i,f'sd'     ] = np.nanmean(list(sd.values())  )
            df.loc[i,f'norm'   ] = np.nanmean(list(norm.values()))
            df.loc[i,f'drought'] = np.nanmean(list(drt.values()) )
            df.loc[i,f'no'     ] = np.nanmean(list(no.values())  )
            df.loc[i,f'mean'   ] = np.nanmean(list(mean.values()))
        print(f'finished_{var}_{i}')
    df.to_csv(PATH+f'\\2_Chapter2_Tables\\3_Drought\\{var}.csv', header=True, sep=',', index=False)
    del drought,data,lonlats,df,ed,sd,norm,drt,no,mean,col_ed,col_sd,col_norm,col_drt,col_no,col_mean




# ++++++++++++ Station Tables ++++++++++++
if __name__ == '__main__':
    lonlats = LonLats()
    creat_file(PATH + f'\\2_Chapter2_Tables\\1_Station')
    n_workers = 40
    results = joblib.Parallel(n_jobs=n_workers, backend='loky', verbose=10)(joblib.delayed(Station_Table)(i) for i in lonlats)
    gc.collect()



# ++++++++++++ Sum Tables ++++++++++++
if __name__ == '__main__':
    var =  ['yield','SPEIs','drought','gp','final_stage','maxt','mint','radn','rain','pet','pets','sw','vpd']
    creat_file(PATH +f'\\2_Chapter2_Tables\\2_Sum')
    n_workers = 40
    results = joblib.Parallel(n_jobs=n_workers, backend='loky', verbose=10)(joblib.delayed(Sum_Table)(i) for i in var)
    gc.collect()



# ++++++++++++ Tables under drought scenario ++++++++++++
if __name__ == '__main__':
    creat_file(PATH + f'\\2_Chapter2_Tables\\3_Drought')
    vars = ['yield','gp','maxt','mint','radn','rain','sw','vpd']
    n_workers = 8
    results = joblib.Parallel(n_jobs=n_workers, backend='loky', verbose=10)(joblib.delayed(Table_drought)(i) for i in vars)
    gc.collect()
