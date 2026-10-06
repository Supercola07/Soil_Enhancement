#%%
import joblib
import pandas as pd
from Global_variables import PATH
from Global_variables import creat_file



def Uncertainty():
    total = pd.DataFrame()
    creat_file(PATH + f"\\4_Chapter4_Uncertainty\\1_Uncertainty")
    for region in [1,2,3,4,5]:
        data = pd.read_csv(PATH+f'\\3_Chapter3_Soil_Simulation\\3.2_Replace_model\\2_Predict\\Region{region}\\random1.csv', header=0)
        df = data[['Lon_Lat','Region']].copy()
        for r in range(1,101):
            d = pd.read_csv(PATH+f'\\3_Chapter3_Soil_Simulation\\3.2_Replace_model\\2_Predict\\Region{region}\\random{r}.csv', header=0)
            df[f'Random_{r}'] = d['RF_SoilID']
        df.to_csv(PATH+f'\\4_Chapter4_Uncertainty\\1_Uncertainty\\Region{region}.csv', header=True, sep=',', index=False)
        total = pd.concat((total,df),axis=0)

    l = {}
    random_cols = [f'Random_{r}' for r in range(1, 101)]
    for _, row in total.iterrows():
        ll = row['Lon_Lat']
        vc = row[random_cols].dropna().value_counts()
        top_vals = vc.sort_values(ascending=False).index.tolist()
        l[ll] = top_vals
    total.to_csv(PATH+f'\\4_Chapter4_Uncertainty\\1_Uncertainty\\Sum.csv', header=True, sep=',', index=False)
    joblib.dump(l, PATH + f"\\4_Chapter4_Uncertainty\\1_Uncertainty\\Sum.pkl")


# ++++++++++++++++++++++++
if __name__ == '__main__':
    Uncertainty()
