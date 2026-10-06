#%%
import gc
import joblib
import numpy as np
import pandas as pd
from APSIMs import Run
from APSIMs import Generate
from Global_variables import PATH
from joblib import Parallel, delayed
from Global_variables import creat_file



def Work_generate(region,name):
    lon1,lat1, _, lon2,lat2, = name.split('_')
    lonlat = f'{lon1}_{lat1}'
    soil_ll = f'{lon2}_{lat2}'
    apsim = Generate(lonlat,soilid=soil_ll)
    apsim.write(PATH + f'\\3_Chapter3_Soil_Simulation\\2_Simulation\\Region{region}\\{name}.apsim')
    print(f'finished_Region{region}_{name}')
    del apsim
def Work_run(region,name):
    Run(PATH + f'\\3_Chapter3_Soil_Simulation\\2_Simulation\\Region{region}\\{name}.apsim')
def Sum_Tables(region):
    def get_soil_values(df):
        data = pd.read_csv(f'D:\\APSIM_Database_0.1deg\\0.Samples\\Soil_Tiffs\\Sum_1m.csv', header=0)
        soil = data.loc[:,'Texture':'Ablbedo']
        soil['Soil_ll'] = data['Lon_Lat']
        df = pd.merge(df,soil, on='Soil_ll', how='left')
        return df

    df = pd.read_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\1_Generate_Samples\\Region{region}.csv", header=0)
    indexs = df.index.values
    for i in indexs:
        lonlat = df.loc[i,'Lon_Lat']
        soil_ll = df.loc[i,'Soil_ll']
        name = f'{lonlat}_SoilID_{soil_ll}'
        ck = pd.read_csv(PATH +f'\\2_Chapter2_Tables\\1_Station\\{lonlat}.csv',header=0)
        ck = ck[(ck[f'drought']==1)|(ck[f'drought']==2)]
        years = ck['year'].values
        df.loc[i,'yield'] = np.mean(ck['yield'])
        df.loc[i,'maxt'] = np.mean(ck['maxt'])
        df.loc[i,'mint'] = np.mean(ck['mint'])
        df.loc[i,'radn'] = np.mean(ck['radn'])
        df.loc[i,'rain'] = np.mean(ck['rain'])
        df.loc[i,'pets'] = np.mean(ck['pets'])
        df.loc[i,'sw'] = np.mean(ck['sw'])
        df.loc[i,'vpd'] = np.mean(ck['vpd'])
        try:
            data = pd.read_csv(PATH + f'\\3_Chapter3_Soil_Simulation\\2_Simulation\\Region{region}\\{name}.out',skiprows=[0,1,3],sep=r'\s+',header=0)
            data = data[data['year'].isin(years)]
            df.loc[i,'Eh_yield'] = np.mean(data['yield'])
        except:
            pass
        print(f'finished_Region{region}_{i} / {df.shape[0]}')
    df = get_soil_values(df)
    creat_file(PATH + f"\\3_Chapter3_Soil_Simulation\\2_Tables")
    df.to_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\2_Tables\\Region{region}.csv", header=True, sep=',',index=False)
    del df,ck,years,data



# ++++++++++++ Generate APSIMs ++++++++++++
if __name__ == '__main__':
    for region in [1,2,3,4,5]:
        l = joblib.load(PATH + f"\\3_Chapter3_Soil_Simulation\\1_Generate_Samples\\Region{region}.pkl")
        creat_file(PATH + f"\\3_Chapter3_Soil_Simulation\\2_Simulation\\Region{region}")
        tasks = []
        for i in l:
            tasks.append(delayed(Work_generate)(region, i))
        Parallel(n_jobs=40, backend='loky', verbose=10)(tasks)
    gc.collect()



# ++++++++++++ Run APSIMs ++++++++++++
if __name__ == '__main__':
    for region in [1,2,3,4,5]:
        l = joblib.load(PATH + f"\\3_Chapter3_Soil_Simulation\\1_Generate_Samples\\Region{region}.pkl")
        tasks = []
        for i in l:
            tasks.append(delayed(Work_run)(region, i))
        Parallel(n_jobs=90, backend='threading', verbose=100)(tasks)
    gc.collect()



# ++++++++++++ Tables ++++++++++++
if __name__ == '__main__':
    tasks = []
    for region in [1,2,3,4,5]:
        tasks.append(delayed(Sum_Tables)(region,))
    Parallel(n_jobs=5, backend='loky', verbose=10)(tasks)
    gc.collect()