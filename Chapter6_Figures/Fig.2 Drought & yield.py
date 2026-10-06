#%%
import os
import numpy as np
import pandas as pd
import scipy.stats as stats
import matplotlib.pyplot as plt
from Global_variables import PATH
import matplotlib.colors as mcolors
from scipy.stats import gaussian_kde
from matplotlib.colors import LinearSegmentedColormap
plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 6


def subpic1(width,height):
    fig = plt.figure(figsize=[width,height], dpi=700)
    left = 0.1
    down = 0.12
    w1 = 0.64
    w2 = 0.16
    sw = 0.085
    h = 0.86
    ax1 = plt.axes([left,       down, w1, h])
    ax2 = plt.axes([left+w1+sw, 0, w2, h+down])
    return ax1,ax2,fig
def Plot_box(region,ax):
    def Boxplot(position, data, ax, cl,cb):
        boxwidth = 0.6
        lw = 0.4
        boxprops = dict(linewidth=0, color='black')
        meanprops = dict(marker='o',
                         markerfacecolor=cl,
                         markeredgecolor='none',
                         markersize=1.5,
                         zorder=3)
        whiskerprops = dict(color=cb, linewidth=lw)
        capprops = dict(color=cb, linewidth=lw)
        box = ax.boxplot(data, positions=[position], showfliers=False, vert=True,
                         patch_artist=True, widths=boxwidth, boxprops=boxprops,
                         whis=[10, 90],
                         meanline=False,
                         showmeans=True, meanprops=meanprops, medianprops={'linestyle': 'None'},
                         whiskerprops=whiskerprops, capprops=capprops,zorder=0)
        box['boxes'][0].set_facecolor(cb)
    def Trend(years, yields):
        years = np.array(years)
        yields = np.array(yields)
        linear = stats.linregress(years, yields)
        intercept, slope, pvalue = linear.intercept, linear.slope, linear.pvalue
        y_trend = intercept + slope * years
        text1 = np.round(slope * 10, 2)
        if pvalue <= 0.001:
            text2 = '***'
        elif pvalue <= 0.01:
            text2 = '**'
        elif pvalue <= 0.05:
            text2 = '*'
        else:
            text2 = 'ns'
        text = f'Slope = {text1} ' + r't $\mathregular{ha^{-1}}$ $\mathregular{10yr^{-1}}$' + f' ({text2})'
        return y_trend,text
    def ylim(region):
        lim, ticks = [], []
        if region == 1:
            lim = [3.5,9.3]
            ticks = [4,5,6,7,8,9]
        elif region == 2:
            lim = [2,9.5]
            ticks = [3,4,5,6,7,8,9]
        elif region == 3:
            lim = [1,9.8]
            ticks = [3,4,5,6,7,8,9]
        elif region == 4:
            lim = [2,9.5]
            ticks = [4,5,6,7,8,9]
        elif region == 5:
            lim = [2,9.4]
            ticks = [4,5,6,7,8,9]
        else:
            pass
        return lim, ticks

    data = pd.read_csv(PATH+f'\\2_Chapter2_Tables\\2_Sum\\yield.csv',header=0)
    data = data[data['Region']==region]
    l = {}
    for year in range(1980,2025):
        values = data[f'{year}'].values
        values = values[~np.isnan(values)]
        values = values/1000
        Boxplot(year, values, ax, '#3DA199','#DBEFED')
        l[year] = np.nanmean(values)
    # +++++ lineplot +++++
    years = list(l.keys())
    yields = list(l.values())
    cline = '#FBD385'
    ax.plot(years,yields, '-', color=cline, linewidth=1,zorder=2)
    # +++++ Trend +++++
    y_trend,text = Trend(years, yields)
    ax.plot(years, y_trend, '-', color='gray', linewidth=0.5,zorder=1)
    ax.text(0.05, 0.05, text, size=6, ha='left', va='bottom', rotation=0,transform=ax.transAxes)
    # +++++ Others +++++
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_linewidth(0.5)
    ax.spines['bottom'].set_linewidth(0.5)
    ax.tick_params(axis='x', which='both', bottom=True, labelbottom=True, top=False, labeltop=False)
    ax.tick_params(axis='y', which='both', left=True, labelleft=True, right=False, labelright=False)
    ax.tick_params(axis='x', length=2, width=0.5, pad=-1, direction='out')
    ax.tick_params(axis='y', length=2, width=0.5, pad=1, direction='out')
    ax.set_xlim([1979,2025])
    ax.set_xticks([1980,1990,2000,2010,2020,2025])
    ax.set_xticklabels(labels=[1980,1990,2000,2010,2020,2025],rotation=45)
    ax.spines['bottom'].set_bounds(1980,2025)
    lim, ticks = ylim(region)
    ax.set_ylim(lim)
    ax.set_yticks(ticks)
    ax.spines['left'].set_bounds(ticks[0], ticks[-1])
    ax.text(-0.07, 0.5, r'Maize yield (t $\mathregular{ha^{-1}}$)', size=6, ha='right', va='center', rotation=90,transform=ax.transAxes)
def Plot_yield_loss(region,ax):
    def density_plot(edy,sdy,ny,x0,ax):
        edy = edy[~np.isnan(edy)]
        sdy = sdy[~np.isnan(sdy)]
        ny = ny[~np.isnan(ny)]
        height = 0.8
        # +++ ED year yield +++
        y = np.linspace(np.min(edy), np.max(edy), 300)
        density = gaussian_kde(edy,bw_method=0.05)
        x = density(y)
        x = (x - np.min(x)) / (np.max(x) - np.min(x)) * height
        ax.fill_betweenx(y,x0,x0+x,color='#7A5D00',alpha=0.6,edgecolor='none')
        ax.plot([x0,x0+height],[np.mean(edy),np.mean(edy)],  color='#7A5D00', linewidth=0.8)
        delta = (np.mean(ny) - np.mean(edy))/np.mean(ny)*100
        ax.text(x0,np.mean(edy)-0.1, f'{round(np.mean(edy),1)} (-{str(round(delta,1))}%)',ha='left',va='top',color='black',fontweight='bold',size=5)
        # +++ SD year yield +++
        y = np.linspace(np.min(sdy), np.max(sdy), 300)
        density = gaussian_kde(sdy,bw_method=0.05)
        x = density(y)
        x = (x - np.min(x)) / (np.max(x) - np.min(x)) * height
        ax.fill_betweenx(y,x0,x0+x,color='#FBC5B4',alpha=1,edgecolor='none')
        ax.plot([x0,x0+height],[np.mean(sdy),np.mean(sdy)],  color='#E0AEB5', linewidth=0.8)
        delta = (np.mean(ny) - np.mean(sdy))/np.mean(ny)*100
        ax.text(x0,np.mean(sdy)-0.1, f'{round(np.mean(sdy),1)} (-{str(round(delta,1))}%)',ha='left',va='top',color='black',fontweight='bold',size=5)
        # +++ Normal year yield +++
        y = np.linspace(np.min(ny), np.max(ny), 300)
        density = gaussian_kde(ny,bw_method=0.05)
        x = density(y)
        x = (x - np.min(x)) / (np.max(x) - np.min(x)) * height
        ax.fill_betweenx(y,x0,x0+x,color='#C7D3E9',alpha=1,edgecolor='none')
        ax.plot([x0,x0+height],[np.mean(ny),np.mean(ny)],  color='#3288BD', linewidth=0.8)
        ax.text(x0,np.mean(ny)+0.1, round(np.mean(ny),1),ha='left',va='bottom',color='black',fontweight='bold',size=5)
    def ylim(region):
        lim, ticks = [], []
        if region == 1:
            lim = [1, 9.5]
            ticks = [2,3,4,5,6,7,8,9]
        elif region == 2:
            lim = [1, 10]
            ticks = [2,3,4,5,6,7,8,9,10]
        elif region == 3:
            lim = [0.3,9.7]
            ticks = [1,2,3,4,5,6,7,8,9]
        elif region == 4:
            lim = [1,9.5]
            ticks = [2,3,4,5,6,7,8,9]
        elif region == 5:
            lim = [1,9.6]
            ticks = [2,3,4,5,6,7,8,9]
        else:
            pass
        return lim, ticks

    df = pd.read_csv(PATH+f'\\2_Chapter2_Tables\\3_Drought\\yield.csv',header=0)
    df = df[df['Region']==region]
    l = {}
    for v in ['ed','sd','norm','drought','no']:
        l[v] = df[v].values/1000
    density_plot(l['ed'],l['sd'],l['no'],1,ax)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_linewidth(0.5)
    ax.spines['bottom'].set_linewidth(0.5)
    ax.tick_params(axis='x', which='both', bottom=True, labelbottom=False, top=False, labeltop=False)
    ax.tick_params(axis='y', which='both', left=True, labelleft=True, right=False, labelright=False)
    ax.tick_params(axis='x', length=0, width=0.5, pad=-2, direction='out')
    ax.tick_params(axis='y', length=2, width=0.5, pad=1, direction='out')
    ax.spines['bottom'].set_bounds(1,1.9)
    ax.spines['bottom'].set_visible(False)
    lim, ticks = ylim(region)
    ax.set_ylim(lim)
    ax.set_yticks(ticks)
    ax.spines['left'].set_bounds(ticks[0], ticks[-1])
def Plot_soil():
    def subpic(width, height):
        fig = plt.figure(figsize=[width, height], dpi=700)
        left = 0.13
        down = 0.14
        w1 = 0.64
        w2 = 0.03
        sw = 0.03
        h = 0.84
        ax1 = plt.axes([left, down, w1, h])
        ax2 = plt.axes([left + w1 + sw, down, w2, h])
        return ax1, ax2, fig
    def get_soil_values(df):
        data = pd.read_csv(f'F:\\APSIM_Database_0.1deg\\0.Samples\\Soil_Tiffs\\Sum_1m.csv', header=0)
        soil = data.loc[:,'Texture':'Ablbedo']
        soil['Lon_Lat'] = data['Lon_Lat']
        df = pd.merge(df,soil, on='Lon_Lat', how='left')
        return df
    def norm_cmap_fade():
        colorbar = ["#BF9000", "#FDE725", "#3EC74E", "#1A93AB", "#1D388A"][::-1]
        cmap = LinearSegmentedColormap.from_list("Fangzheng", colorbar, N=256)
        norm = mcolors.BoundaryNorm(bounds, cmap.N)
        return cmap,norm
    
    ax1, ax2, fig = subpic(2.22, 1.5)
    df = pd.read_csv(PATH+f'\\2_Chapter2_Tables\\3_Drought\\yield.csv', header=0)
    df = get_soil_values(df)
    df['delta'] = (df['no'] - df['drought'])
    df = df[df['delta'] > 0]
    df['delta_pct'] = df['delta']/df['no']*100
    df.dropna(inplace=True)
    x = df['no'].values/1000
    y = df['delta'].values/1000
    z = df['SOC(%)'].values
    quantiles = np.linspace(0, 1, 11)
    bounds = np.nanquantile(z, quantiles)
    bounds = np.unique(bounds)
    cmap,norm = norm_cmap_fade()
    grid_size = 100
    ret = stats.binned_statistic_2d(x, y, z,statistic='mean',bins=grid_size)
    Z_binned = ret.statistic.T
    mesh = ax1.pcolormesh(ret.x_edge, ret.y_edge, Z_binned, cmap=cmap, norm=norm)
    # +++++ Colorbar +++++
    cbar = plt.colorbar(mesh, cax=ax2)
    cbar.outline.set_linewidth(0.5)
    cbar.outline.set_edgecolor('black')
    cbar.ax.tick_params(axis='y', 
                        which='both',
                        width=0.5,
                        length=2,
                        pad=2,
                        direction='out',
                        labelsize=6)
    ticks = [np.round(i,2) for i in bounds]
    cbar.set_ticks(bounds)
    cbar.set_ticklabels(ticks)
    ax2.spines['top'].set_linewidth(0.5)
    ax2.spines['right'].set_linewidth(0.5)
    ax2.spines['left'].set_linewidth(0.5)
    ax2.spines['bottom'].set_linewidth(0.5)
    ax2.text(4.5, 0.5, 'SOC(%)', size=6, ha='left', va='center',rotation=270, transform=ax2.transAxes)
    ax1.spines['top'].set_linewidth(0.5)
    ax1.spines['right'].set_linewidth(0.5)
    ax1.spines['left'].set_linewidth(0.5)
    ax1.spines['bottom'].set_linewidth(0.5)
    ax1.tick_params(axis='x', which='both', bottom=True, labelbottom=True, top=False, labeltop=False)
    ax1.tick_params(axis='y', which='both', left=True, labelleft=True, right=False, labelright=False)
    ax1.tick_params(axis='x', length=2, width=0.5, pad=1, direction='out')
    ax1.tick_params(axis='y', length=2, width=0.5, pad=1, direction='out')
    ax1.text(0.5, -0.12, r'Non-Drought year maize yield (t $\mathregular{ha^{-1}}$)', size=6, ha='center', va='center', rotation=0,transform=ax1.transAxes)
    ax1.text(-0.08, 0.5, r'Drought induced yield loss (t $\mathregular{ha^{-1}}$)', size=6, ha='right', va='center', rotation=90,transform=ax1.transAxes)




# ++++++++++++ Plots of time and drought ++++++++++++
if __name__ == '__main__':
    for region in [1,2,3,4,5]:
        ax1,ax2,fig = subpic1(2.22,1.5)
        Plot_box(region, ax1)
        Plot_yield_loss(region, ax2)
        plt.savefig(PATH + f'\\Figures\\Fig.2\\Region{region}.jpg', dpi=600)
        os.startfile(PATH + f'\\Figures\\Fig.2\\Region{region}.jpg')
        plt.close('all')



# ++++++++++++ Plot of Soil importance ++++++++++++
if __name__ == '__main__':
    Plot_soil()
    plt.savefig(PATH + f'\\Figures\\Fig.2\\Soil.jpg', dpi=600)
    os.startfile(PATH + f'\\Figures\\Fig.2\\Soil.jpg')
    plt.close('all')