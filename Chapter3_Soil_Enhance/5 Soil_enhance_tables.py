#%%
import gc
import pandas as pd
from Global_variables import PATH
from joblib import Parallel, delayed
from Global_variables import creat_file




def Soil_enhance_table(region):
    def get_soil(region):
        sample_soil = pd.read_csv(PATH + f"\\0_Database\\Samples_soil.csv", header=0)
        sample_soil = sample_soil[sample_soil['Region'] == region]
        total_soil_ll = sample_soil['Lon_Lat'].values
        soil_1m = pd.read_csv(f'D:\\APSIM_Database_0.1deg\\0.Samples\\Soil_Tiffs\\Sum_1m.csv', header=0)
        soil_1m = soil_1m.rename(columns={'Lon_Lat': 'Soil_ll'})
        soil_1m = soil_1m[soil_1m['Soil_ll'].isin(total_soil_ll)]
        soil_1m.reset_index(inplace=True,drop=True)
        return soil_1m

    df = pd.read_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\4_Simulation_Tables\\Region{region}.csv",header=0)
    lonlats = df['Lon_Lat'].values
    df.index = lonlats
    sample = pd.read_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\2_Tables\\Region{region}.csv",header=0)
    soil_all = get_soil(region)
    for i in lonlats:
        try:
            yield_ck = df.loc[i,'yield']
            yield_enhance = df.loc[i,'Eh_yield']
            d = soil_all[soil_all['Soil_ll']==i]
            data = sample.copy()
            data = data[data['Lon_Lat'] == i]
            max_index = data['Eh_yield'].idxmax()
            yield_sample = data.loc[max_index,'Eh_yield']
            if yield_sample>yield_enhance:
                soilid = data.loc[max_index,'Soil_ll']
                yield_delta = yield_sample - yield_ck
                df.loc[i, 'Eh_SoilID'] = soilid
                df.loc[i, 'Eh_yield_delta'] = yield_delta
                df.loc[i, 'Eh_yield'] = yield_sample
                df.loc[i, 'Eh_sample'] = 1
            else:
                df.loc[i, 'Eh_sample'] = 0
        except:
            df.loc[i, 'Eh_sample'] = 0
        if df.loc[i,'Eh_yield_delta'] <= 0:
            soilid = df.loc[i,'Lon_Lat']
            yield_ck = df.loc[i,'yield']
            df.loc[i, 'Eh_SoilID'] = soilid
            df.loc[i, 'Eh_yield_delta'] = 0
            df.loc[i, 'Eh_yield'] = yield_ck
            df.loc[i, 'Eh_sample'] = 2
        else:pass
        print(f'finished_Region{region}_{i}')
    df.to_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\5_Soil_enhance_Tables\\Region{region}.csv", header=True, sep=',',index=False)

def Sum_table():
    df = pd.DataFrame()
    for region in [1,2,3,4,5]:
        d = pd.read_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\5_Soil_enhance_Tables\\Region{region}.csv",header=0)
        df = pd.concat((df,d),axis=0)
    df.reset_index(inplace=True,drop=True)
    df.to_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\5_Soil_enhance_Tables\\Sum.csv", header=True,sep=',', index=False)



# ++++++++++++ Soil Enhance Tables ++++++++++++
if __name__ == '__main__':
    creat_file(PATH + f"\\3_Chapter3_Soil_Simulation\\5_Soil_enhance_Tables")
    tasks = []
    for region in [1,2,3,4,5]:
        tasks.append(delayed(Soil_enhance_table)(region,))
    Parallel(n_jobs=5, backend='loky', verbose=10)(tasks)
    gc.collect()


# ++++++++++++ Sum Tables ++++++++++++
if __name__ == '__main__':
    Sum_table()

