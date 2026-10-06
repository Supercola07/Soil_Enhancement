#%%
import gc
import numpy as np
import pandas as pd
from Global_variables import PATH
from IPython.display import display
from joblib import Parallel, delayed
from Global_variables import creat_file



def Table_vars(var):
    def get_Eh_data(lonlat,soil_ll,region):
        original = pd.read_csv(PATH + f'\\2_Chapter2_Tables\\1_Station\\{lonlat}.csv', header=0)
        try:
            eh = pd.read_csv(PATH + f'\\3_Chapter3_Soil_Simulation\\4_Simulation\\{lonlat}_SoilID_{soil_ll}.out',skiprows=[0,1,3],sep=r'\s+', header=0)
            for v in ['maxt','mint','radn','sw','vpd']:
                eh[v] = eh[f'{v}_mean']/eh['DaysAfterSowing']
            eh['rain'] = eh['rain_mean']
            eh['pet'] = eh['pet_mean']
            eh['pets'] = eh['pets_mean']
            eh['gp'] = eh['DaysAfterSowing']
        except:
            try:
                eh = pd.read_csv(PATH + f'\\3_Chapter3_Soil_Simulation\\2_Simulation\\Region{region}\\{lonlat}_SoilID_{soil_ll}.out',skiprows=[0,1,3],sep=r'\s+', header=0)
            except:
                eh = original.copy()
        eh = eh[['year','gp','yield','maxt','mint','radn','rain','pet','pets','sw','vpd']]
        return original,eh
    coord = pd.read_csv(PATH + f"\\0_Database\\Samples_maize.csv", header=0)
    df = pd.read_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\5_Soil_enhance_Tables\\Sum.csv", header=0)
    df = pd.merge(df, coord[['Lon_Lat','Lon','Lat']], on='Lon_Lat', how='left')
    df = df[['Lon_Lat','Lon','Lat','Region','Eh_SoilID']]
    lonlats = df['Lon_Lat'].values
    df.index = lonlats
    for i in lonlats:
        soil_ll = df.loc[i,'Eh_SoilID']
        region = df.loc[i,'Region']
        original,eh = get_Eh_data(i, soil_ll, region)
        years_ed     = original[original[f'drought']==2]['year'].values
        years_sd     = original[original[f'drought']==1]['year'].values
        years_normal = original[original[f'drought']==0]['year'].values
        years_drought= original[(original[f'drought']==2)|(original[f'drought']==1)]['year'].values
        years_no     = original[(original[f'drought']!=2)&(original[f'drought']!=1)]['year'].values
        years_all    = original['year'].values
        for v in ['ed','sd','normal','drought','no','all']:
            original_data = original[original['year'].isin(eval(f'years_{v}'))]
            eh_data = eh[eh['year'].isin(eval(f'years_{v}'))]
            df.loc[i,f'{v}_ol'] = np.nanmean(original_data[var])
            df.loc[i,f'{v}_eh'] = np.nanmean(eh_data[var])
        print(f'finished_{var}_{i}')
    df.to_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\6_Drought_Tables\\{var}.csv", header=True,sep=',', index=False)
    del df,lonlats,soil_ll,original,eh,years_ed,years_sd,years_normal,years_drought,years_no,years_all,original_data,eh_data
def Table_delta(var):
    df = pd.read_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\6_Drought_Tables\\{var}.csv", header=0)
    df['ed'] = df['ed_eh'] - df['ed_ol']
    cols = ['ed','sd', 'normal','drought','no','all']
    for c in cols:
        df[c] = df[f'{c}_eh'] - df[f'{c}_ol']
    df = df[['Lon_Lat','Lon','Lat','Region','Eh_SoilID']+cols]
    df.to_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\6_Drought_Tables\\{var}_delta.csv", header=True, sep=',', index=False)
    print(f'finished_{var}_delta')
def Table_soil():
    def Var_to_name(vars):
        names = []
        dict = {'Texture':'Texture','Texture_Code':'Texture_Code','SOC':'SOC(%)','TN':'TN(%)','AN':'AN(ppm)','CN':'C/N','TP':'TP(%)','AP':'AP(ppm)','pH':'pH','CEC':'CEC(cmol/kg)',
                'Sand':'Sand(%)','Silt':'Silt(%)','Clay':'Clay(%)','BD':'BD(g/cm3)','LL':'LL(mm/mm)','DUL':'DUL(mm/mm)','SAT':'SAT(mm/mm)','KS':'KS(mm/day)','PAWC':'PAWC(mm)',
                'U':'U','CONA':'CONA','Runoff_curve':'Runoff_curve','CNCov':'CNCov','CNRed':'CNRed','Diff_const':'Diff_const','Diff_slope':'Diff_slope','SWCON':'SWCON','Ablbedo':'Ablbedo'}
        for v in vars:
            names.append(dict[v])
        return names
    def get_soil(vars):
        sample_soil = pd.read_csv(PATH + f"\\0_Database\\Samples_soil.csv", header=0)
        total_soil_ll = sample_soil['Lon_Lat'].values
        soil = pd.read_csv(f'D:\\APSIM_Database_0.1deg\\0.Samples\\Soil_Tiffs\\Sum_1m.csv', header=0)
        soil = soil.rename(columns={'Lon_Lat': 'Soil_ll'})
        soil = soil[soil['Soil_ll'].isin(total_soil_ll)]
        soil.reset_index(inplace=True,drop=True)
        name = Var_to_name(vars)
        soil = soil[['Soil_ll']+name]
        soil.columns = ['Soil_ll']+vars
        return soil
    coord = pd.read_csv(PATH + f"\\0_Database\\Samples_maize.csv", header=0)
    df = pd.read_csv(PATH + f"\\3_Chapter3_Soil_Simulation\\5_Soil_enhance_Tables\\Sum.csv", header=0)
    df = pd.merge(df, coord[['Lon_Lat','Lon','Lat']], on='Lon_Lat', how='left')
    df = df[['Lon_Lat','Lon','Lat','Region','Eh_SoilID']]
    lonlats = df['Lon_Lat'].values
    soil_lls = df['Eh_SoilID'].values
    df.index = lonlats
    total_var = ['Texture','SOC','TN','AN','CN','TP','AP','pH','CEC','Sand','Silt','Clay','BD','LL','DUL','SAT','KS','PAWC']
    total_soil = get_soil(total_var)
    soil_original = total_soil[total_soil['Soil_ll'].isin(lonlats)]
    soil_original = soil_original.rename(columns={'Soil_ll':'Lon_Lat'})
    soil_eh = total_soil[total_soil['Soil_ll'].isin(soil_lls)]
    soil_eh = soil_eh.rename(columns={'Soil_ll':'Eh_SoilID'})
    soil_original = pd.merge(df,soil_original, on='Lon_Lat', how='left')
    soil_eh = pd.merge(df, soil_eh, on='Eh_SoilID', how='left')
    soil_original.index = soil_original['Lon_Lat'].values
    soil_eh.index = soil_eh['Lon_Lat'].values
    soil_delta = df.copy()
    for v in total_var:
        if v == 'Texture':
            soil_delta['Texture_old'] = soil_original['Texture']
            soil_delta['Texture_new'] = soil_eh['Texture']
        else:
            soil_delta[v] = soil_eh[v] - soil_original[v]
    display(soil_original.head(10))
    display(soil_eh.head(10))
    display(soil_delta.head(10))
    soil_original.to_csv(PATH + f'\\3_Chapter3_Soil_Simulation\\6_Drought_Tables\\Soil_original.csv', header=True,sep=',', index=False)
    soil_eh.to_csv(PATH + f'\\3_Chapter3_Soil_Simulation\\6_Drought_Tables\\Soil_eh.csv', header=True,sep=',', index=False)
    soil_delta.to_csv(PATH + f'\\3_Chapter3_Soil_Simulation\\6_Drought_Tables\\Soil_delta.csv', header=True,sep=',', index=False)



# ++++++++++++ Tables for climate & yield ++++++++++++
if __name__ == '__main__':
    creat_file(PATH + f"\\3_Chapter3_Soil_Simulation\\6_Drought_Tables")
    tasks = []
    for v in ['yield','gp','maxt','mint','radn','rain','pet','pets','sw','vpd']:
        tasks.append(delayed(Table_vars)(v))
    Parallel(n_jobs=10, backend='loky', verbose=10)(tasks)
    gc.collect()
if __name__ == '__main__':
    for v in ['yield','gp','maxt','mint','radn','rain','pet','pets','sw','vpd']:
        Table_delta(v)
    gc.collect()


# ++++++++++++ Tables for soil ++++++++++++
if __name__ == '__main__':
    Table_soil()