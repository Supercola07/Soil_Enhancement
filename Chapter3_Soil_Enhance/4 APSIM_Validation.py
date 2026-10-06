#%%
import gc
import os
import joblib
import numpy as np
import pandas as pd
from APSIMs import Run
from pathlib import Path
from APSIMs import Generate
from multiprocessing import Pool
from Global_variables import PATH
from joblib import Parallel, delayed
from Global_variables import creat_file


def Work_generate(lonlat,soil_ll):
    name = f'{lonlat}_SoilID_{soil_ll}'
    apsim = Generate(lonlat,soilid=soil_ll)
    apsim.write(PATH + f'\\3_Chapter3_Soil_Simulation\\4_Simulation\\{name}.apsim')
    print(f'finished_{name}')
    del apsim
def Work_run(name):
    Run(PATH + f'\\3_Chapter3_Soil_Simulation\\4_Simulation\\{name}.apsim')
def Work_Check():
    p = Pool(40)
    path = Path(PATH + f'\\3_Chapter3_Soil_Simulation\\4_Simulation')
    apsims = [file.stem for file in path.glob('*.apsim')]
    for i in apsims:
        if os.path.exists(PATH + f'\\3_Chapter3_Soil_Simulation\\4_Simulation\\{i}.out'):
            pass
        else:
            print(f'Not exist {i}.out')
            p.apply_async(func=Work_run, args=(i,))
    p.close()
    p.join()
    gc.collect()
def Sum_Tables(region):
    df = pd.read_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\3.2_Replace_model\\2_Predict\\Region{region}.csv", header=0)
    lonlats = df['Lon_Lat'].values
    df.index = lonlats
    for i in lonlats:
        try:
            rf_soilid = df.loc[i,'RF_SoilID']
            ck = pd.read_csv(PATH + f'\\2_Chapter2_Tables\\1_Station\\{i}.csv', header=0)
            ck = ck[(ck[f'drought'] == 1) | (ck[f'drought'] == 2)]
            years = ck['year'].values
            data = pd.read_csv(PATH+f'\\3_Chapter3_Soil_Simulation\\4_Simulation\\{i}_SoilID_{rf_soilid}.out',skiprows=[0,1,3],sep=r'\s+',header=0)
            data = data[data['year'].isin(years)]
            eh_yield = np.mean(data['yield'])
            eh_yield_delta = eh_yield - df.loc[i, 'yield']
            df.loc[i, 'Eh_SoilID'] = rf_soilid
            df.loc[i, 'Eh_yield_delta'] = eh_yield_delta
            df.loc[i, 'Eh_yield'] = eh_yield
        except:pass
        print(f'finished_Region{region}_{i}')
    df.to_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\4_Simulation_Tables\\Region{region}.csv", header=True, sep=',',index=False)
    del df,lonlats,ck,years,data




# ++++++++++++ Generate APSIMs ++++++++++++
if __name__ == '__main__':
    creat_file(PATH + f"\\3_Chapter3_Soil_Simulation\\4_Simulation")
    tasks = []
    for region in [1,2,3,4,5]:
        df = pd.read_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\3.2_Replace_model\\2_Predict\\Region{region}.csv", header=0)
        df.dropna(inplace=True)
        for i in df.index.values:
            tasks.append((df.loc[i,'Lon_Lat'], df.loc[i,'RF_SoilID']))
    joblib.Parallel(n_jobs=40, backend='loky', verbose=10)(
        joblib.delayed(Work_generate)(lonlat, soil_ll) for lonlat, soil_ll in tasks
    )
    gc.collect()


# ++++++++++++ Run APSIMs ++++++++++++
if __name__ == '__main__':
    path = Path(PATH + f'\\3_Chapter3_Soil_Simulation\\4_Simulation')
    apsims = [file.stem for file in path.glob('*.apsim')]
    print(f'Total APSIMs: {len(apsims)}')
    joblib.Parallel(n_jobs=90, backend='threading', verbose=10)(
        joblib.delayed(Work_run)(i) for i in apsims)
    gc.collect()



# ++++++++++++ Tables ++++++++++++
if __name__ == '__main__':
    creat_file(PATH + f"\\3_Chapter3_Soil_Simulation\\4_Simulation_Tables")
    tasks = []
    for region in [1,2,3,4,5]:
        tasks.append(delayed(Sum_Tables)(region,))
    Parallel(n_jobs=5, backend='loky', verbose=1)(tasks)
    gc.collect()
