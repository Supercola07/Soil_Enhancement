#%%
import os
import math
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats
from Global_variables import PATH
from IPython.display import display
from matplotlib import pyplot as plt
from sklearn.metrics import mean_squared_error
from matplotlib.colors import LinearSegmentedColormap
plt.rcParams['font.family'] = 'Times New Roman'



def R2(y,y_pred):
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r2 = 1 - (ss_res / ss_tot)
    return r2
def nRMSE(o,s):
    n = o.shape[0]
    Pi_Oi = s - o
    sumPi_Oi2 = np.sum(Pi_Oi ** 2)
    result = (100 / np.mean(o)) * ((sumPi_Oi2/n)**0.5)
    return str(result)[0:4]
def RMSE(o,s):
    mse = mean_squared_error(o,s)
    result = math.sqrt(mse)
    return str(result)[0:4]
def Liner(obs, sim):
    linear = stats.linregress(obs, sim)
    head = linear.slope * obs + linear.intercept
    ssr = np.sum((head - obs) ** 2)
    obs_mean = np.mean(obs)
    sst = np.sum((obs - obs_mean) ** 2)
    return linear.slope, linear.intercept, linear.pvalue
def subpic(width, height):
    def set_aspect(w, x=5, y=1.8):
        h = (x * w) / y
        return h
    fig = plt.figure(figsize=[width, height], dpi=700)
    left = 0.17
    down = 0.17
    w = 0.8
    h = set_aspect(w, x=width, y=height)
    ax = plt.axes([left, down, w, h],fc='whitesmoke')
    return ax, fig
def Table_r2_rmse():
    df = pd.DataFrame(index=[1,2,3,4,5],columns=['Region','R2_C_mean','R2_C_std','R2_V_mean','R2_V_std','RMSE_C_mean','RMSE_C_std','RMSE_V_mean','RMSE_V_std'])
    df['Region']=[1,2,3,4,5]
    for region in [1,2,3,4,5]:
        data = pd.read_csv(PATH + f'\\3_Chapter3_Soil_Simulation\\3.2_Replace_model\\1_model\\Region{region}_MC_summary.csv', header=0)
        r2_c = data['r2_train'].values
        r2_v = data['r2_val'].values
        rmse_c = data['rmse_train'].values/1000
        rmse_v = data['rmse_val'].values/1000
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
def Plot_Validation(ax):
    def line_plot(ax,xmin,xmax,a,b,color,lw,style):
        x_values = np.linspace(xmin,xmax, 100)
        y_values = a * x_values + b
        ax.plot(x_values, y_values, color=color, linestyle=style, linewidth=lw,zorder=10)

    df = pd.DataFrame()
    for region in [1,2,3,4,5]:
        d = pd.read_csv(PATH + f'\\3_Chapter3_Soil_Simulation\\4_Simulation_Tables\\Region{region}.csv', header=0)
        df = pd.concat((df,d),axis=0)
    df.reset_index(inplace=True,drop=True)
    display(df.shape)
    rf_pred = df['RF_yield'].values/1000
    apsim_pred = df['Eh_yield'].values/1000
    colors = [(0.0, '#002673'),
              (0.1, '#9CBBFF'),
              (0.2, '#9CD6FF'),
              (0.3, '#6CCE59'),
              (0.4, '#EFFFAD'),
              (0.5, '#FFD599'),
              (0.6, '#FD8D3C'),
              (1.0, '#543005')]
    cmap = LinearSegmentedColormap.from_list("custom_cmap", colors)
    sns.kdeplot(x=rf_pred,
                y=apsim_pred,
                cmap=cmap,
                fill=True,
                thresh=0.05,
                levels=100,
                ax=ax)
    a, b, p = Liner(rf_pred, apsim_pred)
    line_plot(ax,1,12,a,b,'red',  1,'--')
    line_plot(ax,1,12,1,0,'black', 0.5,'-')
    min, max = 2,10.3
    tick = [2,3,4,5,6,7,8,9,10]
    size = 10
    ax.set_xlim([min, max])
    ax.set_ylim([min, max])
    ax.set_xticks(tick)
    ax.set_xticklabels(labels=tick, size=size, rotation=0)
    ax.set_yticks(tick)
    ax.set_yticklabels(labels=tick, size=size, rotation=0)
    ax.tick_params(axis='x', length=3, width=1, pad=2, direction='out')
    ax.tick_params(axis='y', length=3, width=1, pad=2, direction='out')
    ax.text(0.5, -0.14, 'RF-predicted yield with optimal soil '+r'(t $\mathregular{ha^{-1}}$)', size=size, va='center', ha='center', rotation=0,transform=ax.transAxes)
    ax.text(-0.1,0.45, 'APSIM-simulated yield with optimal soil '+r'(t $\mathregular{ha^{-1}}$)', size=size, va='center', ha='right', rotation=90,transform=ax.transAxes)
    ax.text(0.05, 0.9, f'y = {round(a,2)}x {round(b,2)} (p<0.05)', size=size, ha='left', va='center', rotation=0, transform=ax.transAxes)
    r2 = R2(rf_pred, apsim_pred)
    ax.text(0.05, 0.8, r'$\mathregular{R^{2}}$'+f' = {round(r2, 2)}', size=size, ha='left', va='center', rotation=0, transform=ax.transAxes)



# ++++++++++++++++++++++
if __name__ == '__main__':
    Table_r2_rmse()


# ++++++++++++++++++++++
if __name__ == '__main__':
    ax,fig = subpic(3, 3)
    Plot_Validation(ax)
    plt.savefig(PATH + '\\Figures\\Fig.S_APSIM_Validation.jpg', dpi=400)
    os.startfile(PATH + '\\Figures\\Fig.S_APSIM_Validation.jpg')
    plt.close('all')