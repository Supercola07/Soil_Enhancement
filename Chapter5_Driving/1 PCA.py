#%%
import warnings
import numpy as np
import pandas as pd
from Global_variables import PATH
from IPython.display import display
from sklearn.decomposition import PCA
from Global_variables import creat_file
from sklearn.preprocessing import StandardScaler
from factor_analyzer.factor_analyzer import calculate_kmo



def PCA_original():
    df = pd.read_csv(PATH+'\\3_Chapter3_Soil_Simulation\\6_Drought_Tables\\yield_delta.csv', header=0)
    d = pd.read_csv(PATH+'\\3_Chapter3_Soil_Simulation\\6_Drought_Tables\\Soil_delta.csv', header=0)
    d = d[['Lon_Lat','SOC','TN','AN','CN','TP','AP','pH','CEC','Sand','Silt','Clay','BD','LL','DUL','SAT','KS','PAWC']]
    df = pd.merge(df,d,on='Lon_Lat',how='left')
    df = df[df['Lon_Lat']!=df['Eh_SoilID']]
    dominant = df.copy()
    dominant = dominant[['Lon_Lat','Lon','Lat','Region','Eh_SoilID']]
    soilvar = ['SOC','AN','CN','AP','pH','CEC','Sand','Silt','Clay','BD','LL','DUL','SAT','KS','PAWC']
    creat_file(PATH + f'\\5_Chapter5_Driving\\1_PCA_original')
    for region in [1,2,3,4,5]:
        x = df[df['Region']==region][soilvar].copy()
        x = StandardScaler().fit_transform(x)
        pca = PCA(n_components=3)
        result = pca.fit_transform(x)
        data = pd.DataFrame(pca.components_, index=['PCA1', 'PCA2', 'PCA3'], columns=soilvar)
        data = data.T
        warnings.filterwarnings('ignore',message='The inverse of the variance-covariance matrix was calculated using the Moore-Penrose generalized matrix inversion')
        data['KMO'] = calculate_kmo(x)[1]
        explain = pca.explained_variance_ratio_
        eigen = pca.explained_variance_
        data['PCA1_explain'] = explain[0]
        data['PCA2_explain'] = explain[1]
        data['PCA3_explain'] = explain[2]
        data['PCA_SUM_explain'] = np.sum(explain)
        data['C_PCA1'] = data['PCA1']**2 * eigen[0]
        data['C_PCA2'] = data['PCA2']**2 * eigen[1]
        data['C_PCA3'] = data['PCA3']**2 * eigen[2]
        data['C_Total'] = data['C_PCA1'] + data['C_PCA2'] + data['C_PCA3']
        data['Norm'] = np.sqrt(data['C_Total'])
        data['Contribution'] = data['Norm'] / np.sum(data['Norm']) * 100
        data['Region'] = region
        data['Var'] = data.index.values
        data = data[['Var','PCA1','PCA2','PCA3','KMO','PCA1_explain','PCA2_explain','PCA3_explain','PCA_SUM_explain','Contribution','Norm','C_Total']]
        data.to_csv(PATH + f"\\5_Chapter5_Driving\\1_PCA_original\\Region{region}.csv", header=True, sep=',', index=False)
        indexs = df[df['Region']==region].index.values
        recon = np.abs(result @ pca.components_) 
        for j, var in enumerate(soilvar):
            dominant.loc[indexs, f'R_{var}'] = recon[:, j]
        top_idx = np.argmax(recon, axis=1)
        dominant.loc[indexs, 'Dominant_soil'] = [soilvar[i] for i in top_idx]
        dominant.loc[indexs,'PCA1'] = result[:,0]
        dominant.loc[indexs,'PCA2'] = result[:,1]
        dominant.loc[indexs,'PCA3'] = result[:,2]
    dominant['Dominant_PC'] = np.argmax(dominant[['PCA1','PCA2','PCA3']].values, axis=1) + 1
    dominant.to_csv(PATH + f"\\5_Chapter5_Driving\\1_PCA_original\\Dominant.csv", header=True, sep=',', index=False)
    display(dominant.head(10))
def PCA_revise():
    l = {1:[-1,1,-1],
         2:[1,1,-1],
         3:[1,1,1],
         4:[1,-1,1],
         5:[1,1,1],}
    pc = {1:['PC_Water','PC_Nutrient','PC_Other'],
          2:['PC_Water','PC_Nutrient','PC_Other'],
          3:['PC_Water','PC_Other','PC_Nutrient'],
          4:['PC_Water','PC_Other','PC_Nutrient'],
          5:['PC_Water','PC_Other','PC_Nutrient']}
    creat_file(PATH + f'\\5_Chapter5_Driving\\2_PCA_revise')
    data = pd.read_csv(PATH + f"\\5_Chapter5_Driving\\1_PCA_original\\Dominant.csv", header=0)
    for region in [1,2,3,4,5]:
        df = pd.read_csv(PATH + f"\\5_Chapter5_Driving\\1_PCA_original\\Region{region}.csv", header=0)
        df['PCA1'] = df['PCA1']*l[region][0]
        df['PCA2'] = df['PCA2']*l[region][1]
        df['PCA3'] = df['PCA3']*l[region][2]
        df.rename(columns={'PCA1':pc[region][0]}, inplace=True)
        df.rename(columns={'PCA2':pc[region][1]}, inplace=True)
        df.rename(columns={'PCA3':pc[region][2]}, inplace=True)
        df.rename(columns={'PCA1_explain':f'{pc[region][0]}_explain'}, inplace=True)
        df.rename(columns={'PCA2_explain':f'{pc[region][1]}_explain'}, inplace=True)
        df.rename(columns={'PCA3_explain':f'{pc[region][2]}_explain'}, inplace=True)
        indexs = data[data['Region']==region].index.values
        data.loc[indexs,'PCA1'] =data.loc[indexs,'PCA1']*l[region][0]
        data.loc[indexs,'PCA2'] =data.loc[indexs,'PCA2']*l[region][1]
        data.loc[indexs,'PCA3'] =data.loc[indexs,'PCA3']*l[region][2]
        display(df)
        df.to_csv(PATH + f"\\5_Chapter5_Driving\\2_PCA_revise\\Region{region}.csv", header=True, sep=',', index=False)
    data.to_csv(PATH + f"\\5_Chapter5_Driving\\2_PCA_revise\\Dominant.csv", header=True, sep=',', index=False)



# +++++++ PCA original +++++++ 
if __name__ == '__main__':
    PCA_original()


# +++++++ PCA final +++++++ 
if __name__ == '__main__':
    PCA_revise()