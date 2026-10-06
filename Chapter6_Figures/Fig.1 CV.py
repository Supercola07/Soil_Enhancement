#%%
import os
import math
import numpy as np
import pandas as pd
from scipy import stats
from Global_variables import PATH
from matplotlib import pyplot as plt
from sklearn.metrics import mean_squared_error
plt.rcParams['font.family'] = 'Times New Roman'



def Accuracy(y,y_pred):
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r2 = 1 - (ss_res / ss_tot)
    return r2
def Line(obs, sim):
    linear = stats.linregress(obs, sim)
    head = linear[0] * obs + linear[1]
    ssr = np.sum((head - obs) ** 2)
    obs_mean = np.mean(obs)
    sst = np.sum((obs - obs_mean) ** 2)
    r2 = 1 - ssr / sst
    return r2, linear[0], linear[1], linear[2]
def IA(o,s):
    Pi_Oi = s - o
    Pi_O = s - np.mean(o)
    Oi_O = o - np.mean(o)
    sumPi_Oi2 = np.sum((Pi_Oi ** 2))
    sumPi_O_Oi_O2 = np.sum((np.abs(Pi_O) + np.abs(Oi_O)) ** 2)
    result = 1 - sumPi_Oi2 / sumPi_O_Oi_O2
    return str(result)[0:4]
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
def subpic(width,height):
    def set_aspect(w, x=6.69, y=1.8):
        h = (x * w) / y
        return h
    fig = plt.figure(figsize=[width,height], dpi=400)
    w = 0.205
    h = set_aspect(w)
    left = 0.06
    sw1 = 0.03
    sw2 = 0.05
    down = 0.15
    ax1 = plt.axes([left,                     down, w, h], facecolor='whitesmoke')
    ax2 = plt.axes([left + w + sw1,           down, w, h], facecolor='whitesmoke')
    ax3 = plt.axes([left + 2*w + sw1 + sw2,   down, w, h], facecolor='whitesmoke')
    ax4 = plt.axes([left + 3*w + 2*sw1 + sw2, down, w, h], facecolor='whitesmoke')
    return ax1, ax2, ax3, ax4, fig
def plot_GP(ax,C_V):
    color = ['seagreen','mediumslateblue','royalblue', 'tan', 'maroon']
    data = pd.read_excel(PATH + '\\1_Chapter1_CV\\1_Standard\\C&V_Table.xlsx', sheet_name='CV', header=0)
    if C_V == 'all':
        for r in range(1, 6):
            x = data[data['Region'] == r]['Obs_GP'].values
            y = data[data['Region'] == r]['Sim_GP'].values
            ax.plot(x, y, 'o', c=color[r - 1], ms=1)
        obs = data['Obs_GP'].values
        sim = data['Sim_GP'].values
    else:
        for r in range(1,6):
            x = data[(data['Region'] == r)&(data['C_or_V'] == C_V)]['Obs_GP'].values
            y = data[(data['Region'] == r)&(data['C_or_V'] == C_V)]['Sim_GP'].values
            ax.plot(x, y, 'o', c=color[r - 1], ms=1)
        obs = data[data['C_or_V'] == C_V]['Obs_GP'].values
        sim = data[data['C_or_V'] == C_V]['Sim_GP'].values
    r2, slope, inter, _ = Line(obs, sim)
    r2 = Accuracy(obs, sim)
    ax.axline((0, 0), slope=1, linewidth=0.7, color='black', marker='.', zorder=0)
    ax.axline((0, inter), slope=slope, linewidth=1, color='sienna',zorder=0)
    ax.set_xlim(75,199)
    ax.set_ylim(75,199)
    ax.set_xticks([80,100,120,140,160,180])
    ax.set_yticks([80,100,120,140,160,180])
    ax.set_xticklabels(labels=[80,100,120,140,160,180], size=7)
    ax.set_yticklabels(labels=[80,100,120,140,160,180], size=7)
    ax.tick_params(axis='x', pad=1, length=2)
    ax.tick_params(axis='y', pad=1, length=2)
    ax.text(0.05, 0.93, f'y = {str(slope)[0:4]} x + {str(inter)[0:4]}',transform = ax.transAxes,fontsize=7,ha='left')
    ax.text(0.05, 0.83, f'RMSE = {str(RMSE(obs, sim))[0:4]} days', transform=ax.transAxes, fontsize=7, ha='left')
    ax.text(0.05, 0.73, f'nRMSE = {str(nRMSE(obs, sim))[0:4]}%', transform=ax.transAxes, fontsize=7, ha='left')
    ax.text(0.05, 0.63, r'$\mathregular{R^2}$ = ' + str(round(r2,2))[0:4], transform=ax.transAxes, fontsize=7, ha='left')
    ax.text(0.05, 0.53, f'(n = {obs.shape[0]})',transform = ax.transAxes,fontsize=7,ha='left')
    ax.text(0.5, -0.1, 'Observed growth period length (days)',fontsize=7,ha='center',va='top',transform = ax.transAxes)
    if C_V == 'C':
        ax.text(-0.15, 0.5, 'Simulated growth period length (days)',fontsize=7,ha='right',va='center',rotation=90,transform = ax.transAxes)
def plot_yield(ax,C_V):
    def legend(ax,y,x1,x2,color,text):
        ax.plot((x1,x1), (y,y), 'o', color=color, ms=3)
        ax.text(x2, y, text, size=6, ha='left', va='center', rotation=0)
    color = ['seagreen','mediumslateblue','royalblue', 'tan', 'maroon']
    data = pd.read_excel(PATH + '\\1_Chapter1_CV\\1_Standard\\C&V_Table.xlsx', sheet_name='CV', header=0)
    data['Obs_yield'],data['Sim_yield']  = data['Obs_yield']/1000,data['Sim_yield']/1000
    if C_V == 'all':
        for r in range(1, 6):
            x = data[data['Region'] == r]['Obs_yield'].values
            y = data[data['Region'] == r]['Sim_yield'].values
            ax.plot(x, y, 'o', c=color[r - 1], ms=1)
        obs = data['Obs_yield'].values
        sim = data['Sim_yield'].values
    else:
        for r in range(1,6):
            x = data[(data['Region'] == r)&(data['C_or_V'] == C_V)]['Obs_yield'].values
            y = data[(data['Region'] == r)&(data['C_or_V'] == C_V)]['Sim_yield'].values
            ax.plot(x, y, 'o', c=color[r - 1], ms=1)
        obs = data[data['C_or_V'] == C_V]['Obs_yield'].values
        sim = data[data['C_or_V'] == C_V]['Sim_yield'].values
    r2, slope, inter, _ = Line(obs, sim)
    r2 = Accuracy(obs, sim)
    ax.axline((0, 0), slope=1, linewidth=0.7, color='black', marker='.', zorder=0)
    ax.axline((0, inter), slope=slope, linewidth=1, color='sienna', marker='.',zorder=0)
    ax.set_xlim(0.5,15)
    ax.set_ylim(0.5,15)
    ax.set_xticks([2,4,6,8,10,12,14])
    ax.set_yticks([2,4,6,8,10,12,14])
    ax.set_xticklabels(labels=[2,4,6,8,10,12,14], size=7)
    ax.set_yticklabels(labels=[2,4,6,8,10,12,14], size=7)
    ax.tick_params(axis='x', pad=1, length=2)
    ax.tick_params(axis='y', pad=1, length=2)
    ax.text(0.05, 0.93, f'y = {str(slope)[0:4]} x + {str(inter)[0:4]}',transform = ax.transAxes,fontsize=7,ha='left')
    ax.text(0.05, 0.83, f'RMSE = {str(RMSE(obs, sim))[0:4]} '+r't $\mathregular{ha^{-1}}$', transform=ax.transAxes, fontsize=7, ha='left')
    ax.text(0.05, 0.73, f'nRMSE = {str(nRMSE(obs, sim))[0:4]}%', transform=ax.transAxes, fontsize=7, ha='left')
    ax.text(0.05, 0.63, r'$\mathregular{R^2}$ = ' + str(r2)[0:4], transform=ax.transAxes, fontsize=7, ha='left')
    ax.text(0.05, 0.53, f'(n = {obs.shape[0]})',transform = ax.transAxes,fontsize=7,ha='left')
    ax.text(0.5, -0.1, r'Observed maize yield (t $\mathregular{ha^{-1}}$)',fontsize=7,ha='center',va='top',transform = ax.transAxes)
    if C_V == 'V':
        y0 = 1.5
        x1,x2 = 12,12.5
        legend(ax,y0+4,x1,x2,color[0],'NEC')
        legend(ax,y0+3,x1,x2,color[1],'NWC')
        legend(ax,y0+2,x1,x2,color[2],'NCP')
        legend(ax,y0+1,x1,x2,color[3],'SWC')
        legend(ax,y0,  x1,x2,color[4],'SEC')
    else:
        ax.text(-0.11, 0.5, r'Simulated maize yield (t $\mathregular{ha^{-1}}$)',fontsize=7,ha='right',va='center',rotation=90,transform = ax.transAxes)



# ++++++++++++++++++++++
if __name__ == '__main__':
    ax1, ax2, ax3, ax4, fig = subpic(6.69, 1.8)
    plot_GP(ax1,'C')
    plot_GP(ax2,'V')
    plot_yield(ax3,'C')
    plot_yield(ax4,'V')
    plt.savefig(PATH + '\\Figures\\Fig.1_CV_p1.jpg', dpi=400)
    os.startfile(PATH + '\\Figures\\Fig.1_CV_p1.jpg')
    plt.close('all')
    plt.show()