#%%
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from Global_variables import PATH
import matplotlib.colors as mcolors
from Global_variables import creat_file
from scipy.ndimage import gaussian_filter1d
plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 6


def Table_time(region,var):
    def smooth_sliding(data, vars):
        indexs = data.index.values
        for v in vars:
            arr = data[f'{v}'].values.astype(float)
            data[f'smooth_{v}'] = gaussian_filter1d(arr, sigma=1)
        for i in indexs:
            for v in vars:
                d = data[(data.index >= i - 5) & (data.index <= i + 5)]
                data.loc[i, f'sliding_{v}'] = np.mean(d[v].values)
        return data

    df = pd.DataFrame(index=[i for i in range(1980,2025)], columns=['year'])
    data = pd.read_csv(PATH +f'\\2_Chapter2_Tables\\2_Sum\\{var}.csv', header=0)
    data = data[data['Region'] == region]
    for year in range(1980,2025):
        df.loc[year, 'year'] = year
        values = data[str(year)].values
        values = values[~np.isnan(values)]
        mean = np.mean(values)
        std = np.std(values, ddof=1)
        n = len(values)
        sem = std / np.sqrt(n)
        h = 1.96 * sem
        c1_lower = np.percentile(values, 5)
        c1_upper = np.percentile(values, 95)
        c2_lower = mean - 1.96 * std
        c2_upper = mean + 1.96 * std
        c3_lower = mean - h
        c3_upper = mean + h
        df.loc[year,'mean'] = mean
        df.loc[year,'std'] = std
        df.loc[year,'std_lower'] = mean - std
        df.loc[year,'std_upper'] = mean + std
        df.loc[year,'c1_lower'] = c1_lower
        df.loc[year,'c1_upper'] = c1_upper
        df.loc[year,'c2_lower'] = c2_lower
        df.loc[year,'c2_upper'] = c2_upper
        df.loc[year,'c3_lower'] = c3_lower
        df.loc[year,'c3_upper'] = c3_upper
    df = smooth_sliding(df, ['mean','std_lower','std_upper','c1_lower','c1_upper','c2_lower','c2_upper','c3_lower','c3_upper'])
    creat_file(PATH+f'\\Figures\\Fig.S Time_plot\\Time_table')
    df.to_csv(PATH+f'\\Figures\\Fig.S Time_plot\\Time_table\\Region{region}_{var}.csv', header=True, sep=',', index=False)
    print(f'finished_Region{region}_{var}')
def Plot_time(var):
    def subpic(width, height):
        fig = plt.figure(figsize=[width, height], dpi=400)
        w = 0.77
        h = 0.87
        left = 0.19
        down = 0.12
        ax = plt.axes([left, down, w, h])
        return ax
    def ylim(var):
        lim,tick = [],[]
        text = ''
        if var=='maxt':
            lim, tick = [22.5,32], [23,24,25,26,27,28,29,30,31]
            text = 'GMaxT (℃)'
        elif var=='mint':
            lim, tick = [11.5,24.3], [12,14,16,18,20,22,24]
            text = 'GMinT (℃)'
        elif var=='rain':
            lim, tick = [270,1230], [300,400,500,600,700,800,900,1000,1100,1200]
            text = 'GMP (mm)'
        elif var=='radn':
            lim, tick = [14.5,21.2], [15,16,17,18,19,20,21]
            text = r'GMR (MJ $\mathregular{m^{-2}}$ $\mathregular{day^{-1}}$)'
        elif var=='sw':
            lim, tick = [0.205,0.345], [0.22,0.24,0.26,0.28,0.30,0.32,0.34]
            text = r'GSM (mm $\mathregular{mm^{-1}}$)'
        elif var=='vpd':
            lim, tick = [1.09,1.72], [1.1,1.2,1.3,1.4,1.5,1.6,1.7]
            text = r'GVPD (kPa)'
        else:pass
        return lim, tick, text
    def legend(ax,y,x1,x2,color,text):
        linewidth = 0.5
        ax.plot((x1,x2), (y,y), '-', color=color, linewidth=linewidth)
        ax.plot((x1+x2)/2, y, 'o', color=color, ms=0.8,linewidth=0)
        text_s = 0.1
        ax.text(x2+text_s*(x2-x1), y, text, size=5, ha='left', va='center', rotation=0)

    ax = subpic(1.57, 1.57)
    cline =   ['#3288BD','#3DA199','#3EC74E','#FBD385','#FD8D3C']
    cshadow = ['#C1DBEB','#DBEFED','#D1F9D1','#FDF1CE','#FFE8D8']
    for region in [1,2,3,4,5]:
        df = pd.read_csv(PATH+f'\\Figures\\Fig.S Time_plot\\Time_table\\Region{region}_{var}.csv',header=0)
        plot_x = df['year'].values
        plot_y =    df[f'smooth_mean'].values
        plot_ymin = df[f'smooth_c3_lower'].values
        plot_ymax = df[f'smooth_c3_upper'].values
        ax.plot(plot_x, plot_y, '-', color=cline[region-1], linewidth=0.5)
        ax.plot(plot_x, plot_y, 'o', color=cline[region-1], ms=0.8,linewidth=0)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_linewidth(0.5)
    ax.spines['bottom'].set_linewidth(0.5)
    ax.tick_params(axis='x', which='both', bottom=True, labelbottom=True, top=False, labeltop=False)
    ax.tick_params(axis='y', which='both', left=True, labelleft=True, right=False, labelright=False)
    ax.tick_params(axis='x', length=2, width=0.5, pad=-1, direction='out')
    ax.tick_params(axis='y', length=2, width=0.5, pad=1, direction='out')
    ax.set_xlim([1979,2025])
    ax.set_xticks([1980,1990,2000,2010,2020,2024])
    ax.set_xticklabels(labels=[1980,1990,2000,2010,2020,2024],rotation=45,size=6,ha='center')
    ax.spines['bottom'].set_bounds(1980,2024)
    lim, tick, text = ylim(var)
    ax.set_ylim(lim)
    ax.set_yticks(tick)
    ax.set_yticklabels(labels=tick, rotation=0, size=6, ha='right')
    ax.spines['left'].set_bounds(tick[0],tick[-1])
    ax.text(-0.145, 0.5, text, size=6, va='center', ha='right', rotation=90, transform=ax.transAxes)
    if var=='maxt':
        y_top = 31.6
        delta = 0.5
        legend(ax,y_top,1980, 1985, cline[0], 'NEC')
        legend(ax,y_top-1*delta,1980, 1985, cline[1], 'NWC')
        legend(ax,y_top-2*delta,1980, 1985, cline[2], 'NCP')
        legend(ax,y_top-3*delta,1980, 1985, cline[3], 'SWC')
        legend(ax,y_top-4*delta,1980, 1985, cline[4], 'SEC')
    else:pass
    creat_file(PATH + f'\\Figures\\Fig.S Time_plot\\Plot_time')
    plt.savefig(PATH + f'\\Figures\\Fig.S Time_plot\\Plot_time\\{var}.jpg', dpi=600)
    plt.show()
def Plot_histogram(var):
    def subpic(width, height):
        fig = plt.figure(figsize=[width, height], dpi=400)
        w = 0.77
        h = 0.98
        left = 0.19
        down = 0.01
        ax = plt.axes([left, down, w, h])
        return ax
    def y_setting(var):
        lim,tick = [],[]
        text = ''
        if var == 'maxt':
            lim, tick = [33,19], [20,22,24,26,28,30,32]
            text = 'Average GMaxT (℃)'
        elif var == 'mint':
            lim, tick = [26,8], [10,12,14,16,18,20,22,24]
            text = 'Average GMinT (℃)'
        elif var == 'rain':
            lim, tick = [1450,0], [200,400,600,800,1000,1200,1400]
            text = 'Average GMP (mm)'
        elif var == 'radn':
            lim, tick = [22.5,12.5], [14,16,18,20,22]
            text = r'Average GMR (MJ $\mathregular{m^{-2}}$ $\mathregular{day^{-1}}$)'
        elif var == 'sw':
            lim, tick = [0.38,0.15], [0.16,0.20,0.24,0.28,0.32,0.36]
            text = r'Average GSM (mm $\mathregular{mm^{-1}}$)'
        elif var == 'vpd':
            lim, tick = [1.91,0.8], [1,1.2,1.4,1.6,1.8]
            text = r'Average GVPD (kPa)'
        else:
            pass
        k = 0.15
        l1 = lim[0]
        l2 = lim[1] - (lim[0]-lim[1])/(1-k)*k
        figlim = [l1,l2]
        return figlim,lim, tick, text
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
    def x_tick(ax,ylim):
        def tick_lenth(ylim):
            lenth = float(ylim[0]) - float(ylim[1])
            ticklenth = 0.02*lenth
            return ticklenth
        linewidth = 0.5
        size = 4
        y = ylim[1]
        lenth = tick_lenth(ylim)
        for i in [1,2,3,4,5]:
            tick = [[1,2],[3,4],[5,6],[7,8],[9,10]][i-1]
            ax.plot([tick[0], tick[-1]],[y, y], '-', color='black', linewidth=linewidth)
            ax.plot([tick[0], tick[0]], [y-lenth, y], '-', color='black', linewidth=linewidth)
            ax.plot([tick[1], tick[1]], [y-lenth, y], '-', color='black', linewidth=linewidth)
            ax.text(tick[0], y-lenth, 'DY', size=size, ha='center', va='bottom', rotation=90)
            ax.text(tick[1], y-lenth, 'ND', size=size, ha='center', va='bottom', rotation=90)
            region = ['NEC','NWC','NCP','SWC','SEC'][i-1]
            ax.text((tick[0]+tick[1])/2, y-lenth*5, region, size=6, ha='center', va='bottom', rotation=0)

    ax = subpic(1.57, 1.57)
    figlim, ylim, ytick, text = y_setting(var)
    p = 1
    for region in [1,2,3,4,5]:
        for s in [0,1]:
            value = ['drought','no'][s]
            d = pd.read_csv(PATH+f'\\2_Chapter2_Tables\\3_Drought\\{var}.csv',header=0)
            d = d[d.Region==region]
            mean,std = np.mean(d[value]),np.std(d[value])
            plot_gradient_bar(ax, p, ylim[-1], mean, '#A7C0DE', 0.5)
            ax.errorbar([p], mean, yerr=std, fmt='o',
                        capsize=1,capthick=0.3,linewidth = 0.3,ecolor = 'black',
                        markersize = 0.5,color = 'black')
            p = p+1
            print(f'Region{region} {var} of {value}:  {round(mean,2)} ± {round(std,2)}')
    ax.set_xlim([0.5,10.5])
    x_tick(ax, ylim)
    ax.set_xticks([])
    ax.set_xticklabels(labels=[], rotation=0)
    ax.set_ylim(figlim)
    ax.set_yticks(ytick)
    ax.set_yticklabels(labels=ytick, rotation=0, size=6, ha='right')
    ax.tick_params(axis='x', which='both', bottom=False, labelbottom=False, top=False, labeltop=False)
    ax.tick_params(axis='y', which='both', left=True, labelleft=True, right=False, labelright=False)
    ax.tick_params(axis='x', length=2, width=0.5, pad=1, direction='out')
    ax.tick_params(axis='y', length=2, width=0.5, pad=1, direction='out')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_linewidth(0.5)
    ax.spines['bottom'].set_visible(False)
    ax.spines['left'].set_bounds(ytick[0],ytick[-1])
    ax.text(-0.15, 0.49, text, size=6, va='center', ha='right', rotation=90, transform=ax.transAxes)
    creat_file(PATH + f'\\Figures\\Fig.S Time_plot\\Plot_histogram')
    plt.savefig(PATH + f'\\Figures\\Fig.S Time_plot\\Plot_histogram\\{var}.jpg', dpi=600)
    plt.show()




# ++++++++++++ Time Tables ++++++++++++
if __name__ == '__main__':
    vars = ['maxt','mint','radn','rain','pet','pets','sw']
    n_workers = 40
    results = joblib.Parallel(n_jobs=n_workers, backend='loky', verbose=10)(joblib.delayed(Table_time)(r,v) for v in vars for r in [1,2,3,4,5])



# ++++++++++++ Plot Time ++++++++++++
if __name__ == '__main__':
    vars = ['maxt','mint','rain','radn','sw']
    for var in vars:
        Plot_time(var)


# ++++++++++++ Plot Histogram ++++++++++++
if __name__ == '__main__':
    vars = ['maxt','mint','rain','radn','sw']
    for var in vars:
        Plot_histogram(var)