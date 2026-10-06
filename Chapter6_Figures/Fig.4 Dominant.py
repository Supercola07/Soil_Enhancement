#%%
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from Global_variables import PATH
import matplotlib.colors as mcolors
from IPython.display import display
from Global_variables import creat_file
plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 6



def subpic(width, height):
    fig = plt.figure(figsize=[width, height], dpi=600)
    w = 0.9
    h1 = 0.45
    left = 0.1
    down = 0.13
    sh = 0.01
    bx = plt.axes([left, down, w, h1])
    h2 = 1-down-h1-sh
    ax = plt.axes([left, down+h1+sh, w, h2])
    return ax,bx
def Plot_Bubble_Heatmap(ax,region):
    df = pd.read_csv(PATH + f"\\5_Chapter5_Driving\\2_PCA_revise\\Region{region}.csv", header=0)
    vars = df['Var'].values
    df.index = vars
    colors = ['#2B68EB','#277C16','#FD8D3C']
    l_x = [1+0.7*i for i in range(0,vars.shape[0])]
    l_y = [1+0.4*i for i in range(0,3)]
    for j in [0,1,2]:
        color = colors[j]
        pc = ['PC_Water','PC_Nutrient','PC_Other'][j]
        load_min,load_max = 0,0.6
        ms_min,ms_max = 2,11
        mew_min,mew_max = 0.1,0.3
        for i in range(0,vars.shape[0]):
            var = vars[i]
            load = df.loc[var,pc]
            load_abs = np.abs(load)
            ms = ms_min + (load_abs-load_min) / (load_max-load_min)*(ms_max-ms_min)
            mew = mew_min + (load_abs-load_min) / (load_max-load_min)*(mew_max-mew_min)
            ax.plot(l_x[i],l_y[j], 'o', ms=ms, color=color, markeredgecolor='black', markeredgewidth=mew)
            if load>0:
                label = r'$+$'
            else:
                label = r'$-$'
            ax.text(l_x[i]-0.01,l_y[j]-0.005,label,size=4,ha='center',va='center',rotation=0)
    for i in l_x:
        ax.plot((i,i),(0,3),'-',color='gray',linewidth=0.1,zorder=0)
    ax.set_xlim([0.5,11.3])
    ax.set_ylim([0.8,2])
    ax.set_xticks(l_x)
    ax.set_yticks(l_y)
    ax.tick_params(axis='x', length=2, width=0.5, pad=0, direction='out')
    ax.tick_params(axis='y', length=2, width=0.5, pad=-1, direction='out')
    ax.set_xticklabels(labels=vars, rotation=45, size=5, ha='center', va='top')
    ax.set_yticklabels(labels=[])
    for i in [0,1,2]:
        name = ['Water','Nutrient','Other'][i]
        exp = df[f'PC_{name}_explain'].values[0]
        ax.text(0.4,l_y[i],name,size=5,ha='right',va='center',rotation=45)
        ax.text(0.4,l_y[i]-0.135,f'({exp*100:.0f}%)',size=5,ha='right',va='center',rotation=45)
    ax.spines['bottom'].set_linewidth(0.5)
    ax.spines['left'].set_linewidth(0.5)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['bottom'].set_bounds(l_x[0], l_x[-1])
    ax.spines['left'].set_bounds(l_y[0], l_y[-1])
def Plot_Histgram(ax,region):
    def get_data_pct(region):
        data = pd.read_csv(PATH + f"\\5_Chapter5_Driving\\1_PCA_original\\Dominant.csv", header=0)
        data = data[data['Region']==region]
        vars = ['SOC','AN','CN','AP','pH','CEC','Sand','Silt','Clay','BD','LL','DUL','SAT','KS','PAWC']
        df = pd.DataFrame(index=vars,columns=['value'])
        shape = data.shape[0]
        for v in vars:
            d = data[data['Dominant_soil']==v]
            pct = d.shape[0]/shape*100
            df.loc[v,'value'] = pct
        df = df.sort_values('value', ascending=False)
        df = df.T
        return df
    def plot_gradient_bar(ax, x, ymin, ymax, color, width):
        def gradient_color(color, n):
            base_color = mcolors.to_rgba(color)
            colors = []
            for i in range(n):
                alpha = i / n
                colors.append((*base_color[:3], alpha))
            return colors
        n = 100
        colors = gradient_color(color, n)
        y = ymin
        for j in range(0,len(colors)):
            ax.bar(x, width=width, bottom=y, height=(ymax-ymin)/n,color=colors[j], edgecolor='none')
            y = y+(ymax-ymin)/n
    def ylim(region):
        lim = {1:20,2:21,3:34,4:24,5:23}
        tick = {1:[5,10,15],
                2:[5,10,15],
                3:[10,20,30],
                4:[5,10,15,20],
                5:[5,10,15,20]}
        return lim[region],tick[region]

    df = get_data_pct(region)
    vars = ['SOC','AN','CN','AP','pH','CEC','Sand','Silt','Clay','BD','LL','DUL','SAT','KS','PAWC']
    l_x = [1+0.7*i for i in range(0,len(vars))]
    width = 0.25
    for i in range(0,len(vars)):
        var = vars[i]
        position = l_x[i]
        pct = df.loc['value',var]
        plot_gradient_bar(ax, position, 0, pct, '#A7C0DE', width)
        ax.plot((position-0.45*width,position+0.45*width),(0,0),'-',color='gray',linewidth=0.5)
        ax.plot((position-0.45*width,position+0.45*width),(pct,pct),'-',color='gray',linewidth=0.5)
        if pct==0:
            text = '0%'
        else:
            text = f'{pct:.1f}%'
        ax.text(position,pct,text,size=4,ha='center',va='bottom',rotation=0)
    ax.text(-0.06, 0.5, 'Area proportion (%)', size=5, va='center', ha='right', rotation=90, transform=ax.transAxes)
    ax.set_xlim([0.5,11.3])
    lim,tick = ylim(region)
    ax.set_ylim([0,lim])
    ax.set_yticks(tick)
    ax.spines['bottom'].set_visible(False)
    ax.spines['left'].set_linewidth(0.5)
    ax.spines['left'].set_bounds(tick[0],tick[-1])
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.tick_params(axis='x', length=0, width=0, pad=0, direction='out')
    ax.tick_params(axis='y', length=2, width=0.5, pad=0, direction='out')
    ax.set_xticklabels(labels=[])
    ax.set_yticklabels(labels=tick, rotation=0, size=5, ha='right', va='center')
def Check():
    data = pd.read_csv(PATH + f"\\5_Chapter5_Driving\\1_PCA_original\\Dominant.csv", header=0)
    vars = ['SOC','AN','CN','AP','pH','CEC','Sand','Silt','Clay','BD','LL','DUL','SAT','KS','PAWC']
    l = {'SOC':1,'AN':2,'CN':3,'AP':4,'pH':5,'CEC':6,'Sand':7,'Silt':8,'Clay':9,'BD':10,'LL':11,'DUL':12,'SAT':13,'KS':14,'PAWC':15}
    df = pd.DataFrame(index=[1,2,3,4,5,'total'],columns=vars)
    for i in [1,2,3,4,5,'total']:
        if i=='total':
            d = data.copy()
        else:
            d = data[data['Region']==i].copy()
        for v in vars:
            shape = d[d['Dominant_soil']==v].shape[0]
            df.loc[i,v] = shape
    df = df.T
    df['idx'] = df.index.map(l)
    df = df.sort_values('total', ascending=False)
    display(df)
    df1 = pd.DataFrame(index=vars+['opt'],columns=['Raster','pct'])
    total_raster = data.shape[0]
    for v in vars:
        shape = data[data['Dominant_soil']==v].shape[0]
        df1.loc[v,'Raster'] = shape
    df1.loc['opt','Raster'] = total_raster - data.shape[0]
    for v in vars+['opt']:
        pct = df1.loc[v,'Raster']/total_raster*100
        df1.loc[v,'pct'] = f'{pct:.0f}%'
    df1 = df1.sort_values('Raster', ascending=False)
    display(df1)



# +++++++ Fig.4 +++++++
if __name__ == '__main__':
    for region in [1,2,3,4,5]:
        ax,bx = subpic(2.22,1.5)
        Plot_Bubble_Heatmap(bx,region)
        Plot_Histgram(ax,region)
        creat_file(PATH + f'\\Figures\\Fig.4')
        plt.savefig(PATH + f'\\Figures\\Fig.4\\Region{region}.jpg', dpi=1000)
        os.startfile(PATH + f'\\Figures\\Fig.4\\Region{region}.jpg')
        plt.close('all')



# +++++++ Information +++++++
if __name__ == '__main__':
    Check()
