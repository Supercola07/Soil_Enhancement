#%%
import os
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt
from Global_variables import PATH
import matplotlib.colors as mcolors
from matplotlib.patches import Polygon
from scipy.ndimage import gaussian_filter
from matplotlib.colors import LinearSegmentedColormap
plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 6




def subpic(width,height):
    fig = plt.figure(figsize=[width,height], dpi=700)
    left = 0.122
    down = 0.1
    w = 0.875
    h = 0.85
    ax = plt.axes([left,down,w,h])
    return ax,fig
def Plot_facecolor(ax):
    color = '#C1DBEB'
    ax.fill_between([0.5,2.5],[0,0],[10,10], color=color, edgecolor='none',zorder=0,alpha=0.6)
    ax.fill_between([2.5,4.5],[0,0],[10,10], color=color, edgecolor='none',zorder=0,alpha=0.3)
    ax.fill_between([4.5,6.5],[0,0],[10,10], color=color, edgecolor='none',zorder=0,alpha=0.05)
def Plot_ysetting(ax,region):
    lim = {1:[3.8,9.4],
           2:[3.8,9.4],
           3:[3.8,9.4],
           4:[3.8,9.4],
           5:[3.8,9.4]}
    ticks = {1:[4,5,6,7,8,9],
             2:[4,5,6,7,8,9],
             3:[4,5,6,7,8,9],
             4:[4,5,6,7,8,9],
             5:[4,5,6,7,8,9]}
    ax.set_ylim(lim[region])
    ax.set_yticks(ticks[region])
    ax.set_yticklabels(labels=ticks[region], rotation=0, size=6, ha='right')
    ax.tick_params(axis='y', length=2, width=0.5, pad=1, direction='out')
    ax.spines['left'].set_bounds(ticks[region][0], ticks[region][-1])
    ax.spines['left'].set_linewidth(0.5)
    ax.spines['right'].set_visible(False)
    ax.text(-0.08, 0.49, r'Maize yield (t $\mathregular{ha^{-1}}$)', size=6, va='center', ha='right', rotation=90,transform=ax.transAxes)
def Plot_xsetting(ax):
    ax.set_xlim([0.7,3.8])
    ax.set_xticks([1,2,3])
    ax.tick_params(axis='x', length=2, width=0.5, pad=2, direction='out')
    ax.set_xticklabels(labels=['ED years','SD years','ND years'], rotation=0, size=6, ha='center')
    ax.spines['top'].set_visible(False)
    ax.spines['bottom'].set_bounds(1,3)
    ax.spines['bottom'].set_linewidth(0.5)
def t_text(ax,position1,position2,array1,array2):
    ymin, ymax = ax.get_ylim()
    ymax = ymax - (ymax-ymin)*0.01
    lw = 0.4
    lenth = (ymax-ymin)*0.02
    ax.plot([position1, position2], [ymax, ymax], color='black', linewidth=lw)
    ax.plot([position1, position1],   [ymax-lenth, ymax], color='black', linewidth=lw)
    ax.plot([position2, position2], [ymax-lenth, ymax], color='black', linewidth=lw)
    t_stat, p_value = stats.ttest_ind(array1,array2, equal_var=False)
    text = 'ns'
    if p_value>0.01 and p_value<=0.05:
        text = '*'
    elif p_value>0.001 and p_value<=0.01:
        text = '**'
    elif p_value<=0.001:
        text = '***'
    else:pass
    ax.text((position1+position2)/2,ymax-(ymax-ymin)*0.02,f'{text}',ha='center',va='bottom', rotation=0,size=8)
def Histogram(ax,p,y0,mean,bar,width,color):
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
        for j in range(0, len(colors)):
            ax.bar(x, width=width, bottom=y, height=(ymax - ymin) / n, color=colors[j], edgecolor='none')
            y = y + (ymax - ymin) / n
    plot_gradient_bar(ax, p, y0, mean, color, width)
    ax.plot((p,p),(mean,mean),'o',ms=1.5,color='black',zorder=3)
    ax.plot((p,p),(mean,mean+bar),'-',linewidth=0.3,color='gray')
    w = width/2*0.6
    ax.plot((p-w,p+w),(mean+bar,mean+bar),'-',linewidth=0.3,color='gray')
def Point_range(ax,x0,min,q5,mean,q95,max):
    color = 'red'
    ms = 1.5
    width = 0.2
    lc_q = 'blue'
    lw_q = 0.8
    lc_e = 'black'
    lw_e = 0.8
    ax.plot((x0,x0),(mean,mean),'o',ms=ms,color=color,zorder=4)
    # ----- min & max -----
    ax.plot((x0,x0),(min,mean),'-',linewidth=lw_e,color=lc_e,zorder=3)
    ax.plot((x0,x0),(mean,max),'-',linewidth=lw_e,color=lc_e,zorder=3)
    ax.plot((x0-0.5*width,x0+0.5*width),(min,min),'-',linewidth=lw_e,color=lc_e,zorder=3)
    ax.plot((x0-0.5*width,x0+0.5*width),(max,max),'-',linewidth=lw_e,color=lc_e,zorder=3)
def Arrow(ax,x1,y1,x2,y2):
    lw = 0.8
    color = 'red'
    ax.plot((x1,x2),(y1,y2),'-',linewidth=lw,color=color)
    w,h = 0.04,0.08
    y_shift = y2+0.03
    tri = Polygon([(x2-w, y_shift-h), (x2, y_shift), (x2+w, y_shift-h)], closed=True,
                  facecolor=color, alpha=1, edgecolor='none', zorder=0)
    ax.add_patch(tri)
    ax.plot((x1,x1),(y1,y1),'o',ms=1.5,color=color)
    delta_y = y2-y1
    delta_y_per = delta_y/y1 * 100
    y_text = (y1+y2)/2
    ax.text(x1+0.04, y_text, f'{np.round(delta_y, 2)} '+r't $\mathregular{ha^{-1}}$', size=5, ha='left', va='bottom',rotation=0)
    ax.text(x1+0.04, y_text, f'(+{delta_y_per:.1f}%)', size=5, ha='left', va='top',rotation=0)
def Plot_yield_increase(region,ax):
    def get_data(region,scenario):
        data = pd.read_csv(PATH + f"\\4_Chapter4_Uncertainty\\4_Tables\\{scenario}.csv", header=0)
        data = data[data['Lon_Lat'] != data['Eh_SoilID']]
        data.iloc[:,5:] = data.iloc[:,5:]/1000
        data = data[data['Region']==region]
        df = pd.DataFrame(index=[i for i in ['ol','eh','min','q5','q95','max']],columns=['value'])
        for i in ['ol','eh','min','q5','q95','max']: # 'ol','eh','min','q5','q95','max'
            values = data[f'{scenario}_{i}'].values
            mean = np.mean(values)
            df.loc[f'{i}',f'value'] = np.round(mean,3)
        original = data[f'{scenario}_ol'].values
        soil_enhance = data[f'{scenario}_eh'].values
        return df,original,soil_enhance

    lim = {1:[3.8,9.4],
           2:[3.8,9.4],
           3:[3.8,9.4],
           4:[3.8,9.4],
           5:[3.8,9.4]}
    p = 1
    width = 0.2
    l1 = {'Region':region}
    l2 = {'Region':region}
    for i in [0,1,2]:
        scenario = ['ed','sd','no'][i]
        df,original,soil_enhance = get_data(region,scenario)
        ol,eh = np.mean(original),np.mean(soil_enhance)
        sd_ol,sd_eh = np.std(original),np.std(soil_enhance)
        p1 = p-width/2
        p2 = p+width/2
        t_text(ax,p1,p2,original,soil_enhance)
        Histogram(ax, p1, y0=lim[region][0], mean=ol, bar=sd_ol, width=width,color='#A7C0DE')
        Histogram(ax, p2, y0=lim[region][0], mean=eh, bar=sd_eh, width=width,color='#FBC169')
        min,q5,mean,q95,max = df.loc['min','value'],df.loc['q5','value'],df.loc['eh','value'],df.loc['q95','value'],df.loc['max','value']
        Point_range(ax,x0=p2,min=min,q5=q5,mean=mean,q95=q95,max=max)
        p3 = p2+0.15
        Arrow(ax,p3,ol,p3,eh)
        p = p+1
        l1[scenario] = np.round(max-min,3)
        l2[scenario] = f'{min:.2f} ~ {max:.2f}'
def Plot_climate_dyield():
    def get_data():
        df = pd.read_csv(PATH + f'\\3_Chapter3_Soil_Simulation\\6_Drought_Tables\\yield.csv', header=0)
        df['dyield'] = df['drought_eh'] - df['drought_ol']
        df = df[['Lon_Lat','Region','dyield']]
        sample = pd.read_csv(PATH+'\\0_Database\\Samples_maize.csv', header=0)
        df = pd.merge(df, sample[['Lon_Lat','Climate_zone']], on='Lon_Lat')
        df.loc[df['Climate_zone'] == 3, 'Climate_zone'] = 2
        for v in ['maxt','mint','rain']:
            data = pd.read_csv(PATH + f'\\3_Chapter3_Soil_Simulation\\6_Drought_Tables\\{v}.csv', header=0)
            data[v] = data['drought_ol']
            df = pd.merge(df, data[['Lon_Lat',v]], on='Lon_Lat')
        return df
    def subpic(width, height):
        fig = plt.figure(figsize=[width, height], dpi=700)
        left = 0.11
        w1 = 0.64
        w2 = 0.03
        sw1 = 0.03
        sw2 = 0.02
        down1 = 0.13
        h1 = 0.84
        down2 = 0.13
        h2 = down1+h1-down2
        ax1 = plt.axes([left,             down1, w1, h1])
        ax2 = plt.axes([left+w1+sw1,       down2, w2, h2])
        ax3 = plt.axes([left+w1+sw1+w2+sw2, down2, w2, h2])
        return ax1, ax2, ax3, fig
    def norm_cmap_fade(index):
        if index==1:
            colorbar = ['#01665E','#3F8D74','#6FB694','#89C6C4','#86B8DE','#416EAD','#002673']
        else:
            colorbar = ['#F6E8C3','#E0CEA2','#CAB482','#B49A62','#9F8041','#896620','#543005']
        cmap = LinearSegmentedColormap.from_list("Fangzheng", colorbar, N=256)
        norm = mcolors.BoundaryNorm(bounds, cmap.N)
        return cmap,norm
    def Plot_density_contour(ax,x,y,threshold,color,bins=200,sigma=3):
        counts, x_edges, y_edges = np.histogram2d(x, y, bins=200)
        counts_smooth = gaussian_filter(counts, sigma=3)
        flat = counts_smooth.ravel()
        sorted_vals = np.sort(flat)[::-1]
        cumsum = np.cumsum(sorted_vals)
        total = counts_smooth.sum()
        target = threshold * total
        idx = np.searchsorted(cumsum, target, side='left')
        if idx >= len(sorted_vals):
            level = sorted_vals[-1]
        else:
            level = sorted_vals[idx]
        x_centers = (x_edges[:-1] + x_edges[1:]) / 2
        y_centers = (y_edges[:-1] + y_edges[1:]) / 2
        X, Y = np.meshgrid(x_centers, y_centers)
        ax.contour(X, Y, counts_smooth.T, levels=[level], colors=color, linewidths=0.5, linestyles='-')
        inside_mask = counts_smooth.T >= level
        inside_samples = np.sum(counts.T[inside_mask])
        print(f"Plot_density_contour1: target={threshold:.1%}, level={level:.2f}, "f"圈内原始样本≈{inside_samples}/{len(x)} ({inside_samples/len(x):.1%})")
    def legend(axis,mesh,if_ytick,name):
        cbar = plt.colorbar(mesh, cax=axis)
        cbar.outline.set_linewidth(0.5)
        cbar.outline.set_edgecolor('black') 
        axis.spines['top'].set_linewidth(0.5)
        axis.spines['right'].set_linewidth(0.5)
        axis.spines['left'].set_linewidth(0.5)
        axis.spines['bottom'].set_linewidth(0.5)
        axis.text(0.5, -0.03, name, size=6, ha='center', va='top',rotation=0, transform=axis.transAxes)
        if if_ytick is True:
            cbar.ax.tick_params(axis='y', 
                                which='both',
                                width=0.5,
                                length=2,
                                pad=0, 
                                direction='out',
                                labelsize=6) 
            ticks = [np.round(i/1000,1) for i in bounds]
            cbar.set_ticks(bounds)
            cbar.set_ticklabels(ticks)
            axis.text(3.5, 0.5, r'Maize yield increse (t $\mathregular{ha^{-1}}$)', size=6, ha='left', va='center',rotation=270, transform=axis.transAxes)
        else:
            cbar.ax.tick_params(axis='y',
                                which='both',
                                width=0.5,
                                length=2,
                                pad=0,
                                direction='out',
                                labelsize=6)
            ticks = [np.round(i,2) for i in bounds]
            cbar.set_ticks(bounds)
            cbar.set_ticklabels([])
    
    ax1, ax2, ax3, fig = subpic(2.22, 1.5)
    df = get_data()
    df = df[(df['maxt'] > 15) & (df['maxt'] < 34) & (df['rain'] < 1500)]
    x = df['rain'].values
    y = df['maxt'].values
    z = df['dyield'].values
    zone = df['Climate_zone'].values
    valid = ~np.isnan(x) & ~np.isnan(y) & ~np.isnan(z)
    x = x[valid]
    y = y[valid]
    z = z[valid]
    zone = zone[valid]
    bounds = np.array([0,100,200,300,400,500,600,np.nanmax(z)])
    grid_size = 200
    ret = stats.binned_statistic_2d(x, y, z, statistic='mean', bins=grid_size)
    Z_binned = ret.statistic.T 
    counts1, _, _ = np.histogram2d(x, y, bins=[ret.x_edge, ret.y_edge], weights=(zone == 1).astype(float)) # 统计每个网格内 zone 1 和 zone 2 的样本数
    counts2, _, _ = np.histogram2d(x, y, bins=[ret.x_edge, ret.y_edge], weights=(zone == 2).astype(float))
    zone_grid_raw = np.full(counts1.shape, np.nan)
    zone_grid_raw[counts1 > counts2] = 1
    zone_grid_raw[counts2 > counts1] = 2
    tie_mask = (counts1 == counts2) & (counts1 > 0)
    zone_grid_raw[tie_mask] = 1
    zone_grid = zone_grid_raw.T
    Z_zone1 = np.ma.masked_where(zone_grid != 1, Z_binned)
    Z_zone2 = np.ma.masked_where(zone_grid != 2, Z_binned)
    cmap1, norm1 = norm_cmap_fade(1)
    mesh1 = ax1.pcolormesh(ret.x_edge, ret.y_edge, Z_zone1, cmap=cmap1, norm=norm1)
    cmap2, norm2 = norm_cmap_fade(2)
    mesh2 = ax1.pcolormesh(ret.x_edge, ret.y_edge, Z_zone2, cmap=cmap2, norm=norm2)  # pcolormesh 画出矩形网格图
    Plot_density_contour(ax1, x, y,threshold=0.5,color='black',bins=200,sigma=1)
    Plot_density_contour(ax1, x, y,threshold=0.95,color='gray',bins=300,sigma=2)
    legend(ax2,mesh1,if_ytick=False,name='TZ')
    legend(ax3,mesh2,if_ytick=True,name='SZ')
    ax1.spines['top'].set_linewidth(0.5)
    ax1.spines['right'].set_linewidth(0.5)
    ax1.spines['left'].set_linewidth(0.5)
    ax1.spines['bottom'].set_linewidth(0.5)
    ax1.tick_params(axis='x', which='both', bottom=True, labelbottom=True, top=False, labeltop=False)
    ax1.tick_params(axis='y', which='both', left=True, labelleft=True, right=False, labelright=False)
    ax1.tick_params(axis='x', length=2, width=0.5, pad=1, direction='out')
    ax1.tick_params(axis='y', length=2, width=0.5, pad=1, direction='out')
    ax1.set_xticks([200,400,600,800,1000,1200,1400])
    ax1.set_yticks([16,18,20,22,24,26,28,30,32])
    ax1.text(0.5, -0.12, 'GMP (mm)', size=5, ha='center', va='center', rotation=0,transform=ax1.transAxes)
    ax1.text(-0.1, 0.5, 'GMaxT (℃)', size=5, ha='right', va='center', rotation=90,transform=ax1.transAxes)
    plt.savefig(PATH + f'\\Figures\\Fig.3\\climate_dyield.jpg', dpi=800)
    os.startfile(PATH + f'\\Figures\\Fig.3\\climate_dyield.jpg')
    plt.close('all')



# ++++++++++++ Fig.3 (Part 1) ++++++++++++
if __name__ == '__main__':
    for region in [1,2,3,4,5]:
        ax,fig = subpic(2.22,1.5)
        Plot_ysetting(ax,region)
        Plot_xsetting(ax)
        Plot_yield_increase(region,ax)
        plt.savefig(PATH + f'\\Figures\\Fig.3\\Region{region}.jpg', dpi=800)
        os.startfile(PATH + f'\\Figures\\Fig.3\\Region{region}.jpg')
        plt.close('all')


# ++++++++++++ Fig.3 (Part 2) ++++++++++++
if __name__ == '__main__':
    Plot_climate_dyield()