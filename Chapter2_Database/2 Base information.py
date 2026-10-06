import joblib
import datetime
import numpy as np
import pandas as pd
from multiprocessing import Pool
from Global_variables import PATH
from Global_variables import LonLats
from Global_variables import creat_file



def Base(lonlat,region):
    def date_range(region):
        st, tar, end = np.nan, np.nan, np.nan
        df = pd.read_excel(PATH + '\\0_Database\\Sowing windows.xlsx',sheet_name='Setting', header=0, index_col=0)
        st_mon, st_day = df.loc[region, 'Start'].month, df.loc[region, 'Start'].day
        tar_mon, tar_day = df.loc[region, 'Target'].month, df.loc[region, 'Target'].day
        end_mon, end_day = df.loc[region, 'End'].month, df.loc[region, 'End'].day
        st = (datetime.date(1981, st_mon, st_day) - datetime.date(1981, 1, 1)).days + 1
        tar = (datetime.date(1981, tar_mon, tar_day) - datetime.date(1981, 1, 1)).days + 1
        end = (datetime.date(1981, end_mon, end_day) - datetime.date(1981, 1, 1)).days + 1
        return st, tar, end
    def sw_reset(lonlat):
        sw = pd.read_csv(f"D:\\APSIM_Database_0.1deg\\3.Soil_Moisture\\{lonlat}.csv", header=0)
        sw = sw[sw['month'] == 1]
        years = sw['year'].values
        sw.index = years
        text = "if day = 2 then\n"
        for year in years:
            values = sw.loc[year, 'Depth_1':'Depth_8'].values
            values = [f'{i:.3f}' for i in values]
            sw_string = " ".join(values)
            if year == 1980:
                string =  f"   if year = {year} then\n"
                string += f"      'soil Water' set sw = {sw_string}\n"
                text += string
            else:
                string =  f"   elseif year = {year} then\n"
                string += f"      'soil Water' set sw = {sw_string}\n"
                text += string
        text += f"   endif\n"
        text += f"endif\n"
        return text

    # +++++ Rainfall +++++
    met = pd.read_csv(f'D:\\APSIM_Database_0.1deg\\1.MET\\{lonlat}.met',skiprows=[0,1,2,3,4,5,6,7,9],sep=r'\s+', header=0)
    sum_10days = []
    sum_allyear =[]
    st, tar, end = date_range(region)
    for year in range(1980,2025):
        df = met[(met.year==year)&(met.day>=st)&(met.day<=tar)]
        sum1 = np.sum(df.rain.values)
        sum_10days.append(sum1)
        df = met[(met.year==year)]
        sum2 = np.sum(df.rain.values)
        sum_allyear.append(sum2)
    sum_10days = np.mean(sum_10days)
    sum_allyear =np.mean(sum_allyear)
    # +++++ Sow Date +++++
    l = {}
    lon,lat = [float(x) for x in lonlat.split('_')]
    l['Region'] = region
    l['Region_name'] = {1:'NEC',2:'NWC',3:'NCP',4:'SWC',5:'SEC'}[region]
    l['Lon'] = lon
    l['Lat'] = lat
    l['sum10days'] = np.round(sum_10days, 3)
    l['sum_allyear'] = np.round(sum_allyear, 3)
    st = datetime.datetime(1981, 1, 1) + datetime.timedelta(days=st - 1)
    tar = datetime.datetime(1981, 1, 1) + datetime.timedelta(days=tar - 1)
    end = datetime.datetime(1981, 1, 1) + datetime.timedelta(days=end - 1)
    st_mon,st_day = st.month,st.day
    end_mon, end_day = end.month, end.day
    reset = (datetime.date(1948,st_mon,st_day) - datetime.timedelta(days=1)).strftime('%d-%b')
    st = datetime.date(1948, st_mon, st_day).strftime('%d-%b')
    end = datetime.date(1948, end_mon, end_day).strftime('%d-%b')
    range_str = st + ', ' + end
    reset, range_str, end = str(reset), str(range_str), str(end)
    l['reset'] = reset
    l['range'] = range_str
    l['end'] = end
    # +++++ Other +++++
    runoff = ''
    l['runoff'] = runoff
    text = sw_reset(lonlat)
    l['sw_reset'] = text
    joblib.dump(l, PATH+f'\\0_Database\\Base_information\\{lonlat}.pkl')
    print(f'finished_Region{region} {lonlat}')





# ++++++++++++ Base_information ++++++++++++
if __name__ == '__main__':
    p = Pool(50)
    creat_file(PATH + '\\0_Database\\Base_information')
    for region in [1,2,3,4,5]:
        lonlats = LonLats(region)
        for i in lonlats:
            p.apply_async(func=Base, args=(i, region))
    p.close()
    p.join()