#%%
import gc
import joblib
import numpy as np
import pandas as pd
from Global_variables import PATH
from Global_variables import LonLats
from Global_variables import creat_file



def Generate_Samles(region):
    randomseed = 23
    lonlats = LonLats(region=region)
    soil = pd.read_csv(PATH + f"\\0_Database\\Samples_soil.csv", header=0)
    soil = soil[soil['Region']==region]
    soil['Soil_ll'] = soil['Lon_Lat']
    soil = soil[['Soil_ll','Lon','Lat','Region']]
    n_soil = soil.shape[0]
    n_lonlat = len(lonlats)
    # 2. Batch 1
    base_alloc = (lonlats * (n_soil // n_lonlat + 1))[:n_soil]
    st_alloc = base_alloc.copy()
    np.random.seed(randomseed)
    np.random.shuffle(st_alloc)
    df1 = soil.sample(frac=1, random_state=randomseed+1).reset_index(drop=True)
    df1['Lon_Lat'] = st_alloc
    l = {'df1': df1[['Lon_Lat', 'Soil_ll']].copy()}
    # 3. Batch 2-5
    for loop in [2,3,4,5]:
        df = df1[['Soil_ll']].copy()
        st_alloc_2 = base_alloc.copy()
        np.random.seed(randomseed + loop)
        np.random.shuffle(st_alloc_2)
        df['Lon_Lat'] = st_alloc_2
        existing = pd.concat([l[f'df{i}']['Lon_Lat'] for i in range(1, loop)], axis=1).values
        for i in range(100):
            collision_mask = np.any(df['Lon_Lat'].values[:, None] == existing, axis=1)
            bad_indices = np.where(collision_mask)[0]
            n_collisions = len(bad_indices)
            if n_collisions == 0:
                break
            good_indices = np.where(~collision_mask)[0]
            if len(good_indices) == 0:
                break
            n_swap = min(n_collisions, len(good_indices))
            current_seed = randomseed + 200 + loop * 10 + i
            np.random.seed(current_seed)
            selected_bad = np.random.choice(bad_indices, size=n_swap, replace=False)
            selected_good = np.random.choice(good_indices, size=n_swap, replace=False)
            vals_bad = df.loc[selected_bad, 'Lon_Lat'].values.copy()
            vals_target = df.loc[selected_good, 'Lon_Lat'].values.copy()
            df.loc[selected_bad, 'Lon_Lat'] = vals_target
            df.loc[selected_good, 'Lon_Lat'] = vals_bad
        else:
            collision_mask = np.any(df['Lon_Lat'].values[:, None] == existing, axis=1)
        l[f'df{loop}'] = df
    
    df2 = l['df2']
    df3 = l['df3']
    df4 = l['df4']
    df5 = l['df5']
    # 4. output
    sample = pd.concat([df1[['Lon_Lat', 'Soil_ll']],
                        df2[['Lon_Lat', 'Soil_ll']],
                        df3[['Lon_Lat', 'Soil_ll']],
                        df4[['Lon_Lat', 'Soil_ll']],
                        df5[['Lon_Lat', 'Soil_ll']]], ignore_index=True)
    sample['Region'] = region
    sample = sample.sort_values(by=['Lon_Lat','Soil_ll'], ascending=True)
    sample.reset_index(drop=True,inplace=True)
    duplicates = sample.duplicated(subset=['Lon_Lat', 'Soil_ll']).sum()
    print(f'finished_Region{region}   {sample.shape}   Duplicates: {duplicates}')
    creat_file(PATH + f"\\3_Chapter3_Soil_Simulation\\1_Generate_Samples")
    sample.to_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\1_Generate_Samples\\Region{region}.csv", header=True, sep=',',index=False)
def Save_samples(region):
    sample = pd.read_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\1_Generate_Samples\\Region{region}.csv", header=0)
    indexs = sample.index.values
    l = []
    for i in indexs:
        lonlat = sample.loc[i, "Lon_Lat"]
        soil_ll = sample.loc[i, "Soil_ll"]
        name = f'{lonlat}_SoilID_{soil_ll}'
        l.append(name)
    print(f'finished_Region{region}_lenth({len(l)})')
    joblib.dump(l, PATH + f"\\3_Chapter3_Soil_Simulation\\1_Generate_Samples\\Region{region}.pkl")



# ++++++++++++ Generate Samles ++++++++++++
if __name__ == '__main__':
    for region in [1,2,3,4,5]:
        Generate_Samles(region)


# ++++++++++++ Save samples ++++++++++++
if __name__ == '__main__':
    for region in [1,2,3,4,5]:
        Save_samples(region)
    gc.collect()