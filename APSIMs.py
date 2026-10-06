#%%
import os
import joblib
import subprocess
import pandas as pd
from Global_variables import PATH
import xml.etree.ElementTree as ET




def Mange1():
    Init  = f"ResetSoil='True'\n"
    Init += f"if_sow = 0\n"
    Init += f"if_hav = 0\n"
    Init += f"maxt_mean = 0\n"
    Init += f"mint_mean = 0\n"
    Init += f"rain_mean = 0\n"
    Init += f"radn_mean = 0\n"
    Init += f"pet_mean = 0\n"
    Init += f"pets_mean = 0\n"
    Init += f"sw_mean = 0\n"
    Init += f"vpd_mean = 0\n"
    Init += f"Runoff_mean = 0"
    return Init
def Mange2(base):
    fer = 180
    density = 6.5
    start_of_day = f"if ResetSoil='True' then\n"
    start_of_day += f"   if (today = date('1-Jan')) then\n"
    start_of_day += f"       !'soil Water' reset\n"
    start_of_day += f"       'soil Nitrogen' reset\n"
    start_of_day += f"       'Phosphorus' reset\n"
    start_of_day += f"       'SurfaceOrganicMatter' reset\n"
    start_of_day += f"       !SurfaceOrganicMatter add_surfaceom name = 'maize', type = 'maize', mass = {1} (kg/ha), n={1} (kg/ha), p={1} (kg/ha)\n"
    start_of_day += f"       !SurfaceOrganicMatter tillage type = 'user_defined', f_incorp = {0} (0-1), tillage_depth = 100 (mm)\n"
    start_of_day += f"       act_mods reseting\n"
    start_of_day += f"   endif\n"
    start_of_day += f"endif\n"
    start_of_day += f"if ResetSoil='False' then\n"
    start_of_day += f"   if (today = date('1-Jan')) then\n"
    start_of_day += f"       'SurfaceOrganicMatter' reset\n"
    start_of_day += f"       !SurfaceOrganicMatter add_surfaceom name = 'maize', type = 'maize', mass = {1} (kg/ha), n={1} (kg/ha), p={1} (kg/ha)\n"
    start_of_day += f"       !SurfaceOrganicMatter tillage type = 'user_defined', f_incorp = {0} (0-1), tillage_depth = 100 (mm)\n"
    start_of_day += f"   endif\n"
    start_of_day += f"endif\n"
    start_of_day += f"\n"
    start_of_day += f"if (date_within('{base['range']}') = 1) and if_sow = 0 then\n"
    start_of_day += f"    if (rain[10] >= {base['sum10days']} OR (today = date('{base['end']}'))) then\n"
    start_of_day += f"       maize sow plants = {density}, sowing_depth = 50, cultivar = {base['Region_name']}, row_spacing = 600, crop_class = plant\n"
    start_of_day += f"       fertiliser apply amount = {fer} (kg/ha), depth = 30 (mm), type = 'urea_N'\n"
    start_of_day += f"       'irrigation' set irrigation_efficien_CY_ = 1.0\n"
    start_of_day += f"       irrigation apply amount = 15 (mm)\n"
    start_of_day += f"       if_sow = 1\n"
    start_of_day += f"    endif\n"
    start_of_day += f"endif\n"
    start_of_day += f"\n"
    start_of_day += f"if if_sow = 1 and if_hav = 0 then\n"
    start_of_day += f"   maxt_mean = maxt_mean + MaxT\n"
    start_of_day += f"   mint_mean = mint_mean + MinT\n"
    start_of_day += f"   rain_mean = rain_mean + Rain\n"
    start_of_day += f"   radn_mean = radn_mean + Radn\n"
    start_of_day += f"   pet_mean = pet_mean + eo\n"
    start_of_day += f"   pets_mean = pets_mean + eos\n"
    start_of_day += f"   sw_mean = sw_mean + (sw(1)*4.5 + sw(2)*4.6 + sw(3)*7.5 + sw(4)*12.3 + sw(5)*20.4 + sw(6)*33.6 + sw(7)*17.1)/100\n"
    start_of_day += f"   vpd_mean = vpd_mean + vpd\n"
    start_of_day += f"   Run_off = runoff*{base['runoff_ratio']}\n"
    start_of_day += f"   {base['runoff']}irrigation apply amount = Run_off (mm)\n"
    start_of_day += f"   {base['runoff']}Runoff_mean = Runoff_mean + Run_off\n"
    start_of_day += f"endif\n"
    return start_of_day
def Generate(lonlat,soilid=None,year_st=None,year_ed=None):
    # ++++ base ++++
    base = joblib.load(PATH+f'\\0_Database\\Base_information\\{lonlat}.pkl')
    if soilid is None: soil = pd.read_csv(f'D:\\APSIM_Database_0.1deg\\2.Soil\\{lonlat}.csv', header=0)
    else: soil = pd.read_csv(f'F:\\APSIM_Database_0.1deg\\2.Soil\\{soilid}.csv', header=0)
    apsim = ET.ElementTree(file=PATH+f'\\0_Database\\Standard_region{base["Region"]}.apsim')
    root = apsim.getroot()
    # ++++ Name ++++
    if soilid is None: root[0].attrib = {'name': lonlat}
    else:              root[0].attrib = {'name': f'{lonlat}_SoilID_{soilid}'}
    # ++++ MET ++++
    root[0][0][0].text = f'F:\\APSIM_Database_0.1deg\\1.MET\\{lonlat}.met'
    # ++++ Time ++++
    if year_st is None:st = 1980
    else: st = year_st
    if year_ed is None:ed = 2024
    else: ed = year_ed
    root[0][1][0].text = f'01/01/{st}'
    root[0][1][1].text = f'31/12/{ed}'
    # ++++ Lon Lat ++++
    root[0][3][1][1].text = str(base['Lon'])
    root[0][3][1][2].text = str(base['Lat'])
    # ++++ Soil ++++
    for u in range(0,8):
        root[0][3][1][4][1][u].text = str(soil.loc[u,'BD(g/cm3)'])[0:5]
        root[0][3][1][4][2][u].text = str(soil.loc[u,'AirDry(mm/mm)'])[0:5]
        root[0][3][1][4][3][u].text = str(soil.loc[u,'LL(mm/mm)'])[0:5]
        root[0][3][1][4][4][u].text = str(soil.loc[u,'DUL(mm/mm)'])[0:5]
        root[0][3][1][4][5][u].text = str(soil.loc[u,'SAT(mm/mm)'])[0:5]
        root[0][3][1][4][6][u].text = str(soil.loc[u,'KS(mm/day)'])[0:5]
        root[0][3][1][4][7][1][u].text = str(soil.loc[u,'LL(mm/mm)'])[0:5]
        root[0][3][1][5][0].text = str(soil.loc[u,'CONA'])[0:5]
        root[0][3][1][5][1].text = str(soil.loc[u,'U'])[0:5]
        root[0][3][1][5][6].text = str(soil.loc[u,'Diff_const'])[0:5]
        root[0][3][1][5][7].text = str(soil.loc[u,'Diff_slope'])[0:5]
        root[0][3][1][5][8].text = str(soil.loc[u,'Ablbedo'])[0:5]
        root[0][3][1][5][9].text = str(soil.loc[u,'Runoff_curve'])[0:5]
        root[0][3][1][5][10].text = str(soil.loc[u,'CNRed'])[0:5]
        root[0][3][1][5][11].text = str(soil.loc[u,'CNCov'])[0:5]
        root[0][3][1][5][17][u].text = str(soil.loc[u,'SWCON'])[0:5]
        root[0][3][1][6][1][u].text = str(soil.loc[u,'NO3_N_kgha'])[0:5]
        root[0][3][1][6][2][u].text = str(soil.loc[u,'NH4_N_kgha'])[0:5]
        root[0][3][1][6][4][u].text = str(soil.loc[u,'SOC(%)'])[0:5]
        root[0][3][1][6][5][u].text = str(soil.loc[u,'pH'])[0:5]
        root[0][3][1][7][3][u].text = str(soil.loc[u,'pH'])[0:5]
        root[0][3][1][7][4][u].text = str(soil.loc[u,'CEC(cmol/kg)'])[0:5]
        root[0][3][1][7][5][u].text = str(soil.loc[u,'Sand(%)'])[0:5]
        root[0][3][1][7][6][u].text = str(soil.loc[u,'Silt(%)'])[0:5]
        root[0][3][1][7][7][u].text = str(soil.loc[u,'Clay(%)'])[0:5]
        root[0][3][1][8][5][u].text = str(soil.loc[u,'AP(ppm)'])[0:5]
        root[0][3][1][9][1].text = str(soil.loc[u, 'Root(kg/ha)'])[0:5]
        root[0][3][1][9][2].text = str(soil.loc[0, 'C/N'])[0:5]
        root[0][3][1][9][6][u].text = str(soil.loc[u,'SOC(%)'])[0:5]
    root[0][3][2][0][0].text = base['sw_reset']
    root[0][3][4][0][0].text = PATH+'\\0_Database\\Maize.xml'
    # ++++ Management ++++
    Init = Mange1()
    start_of_day = Mange2(base)
    root[0][3][5][0][0][0].text = Init
    root[0][3][5][0][1][0].text = start_of_day
    # for child in root[0][3][5][0][1]:
    #     print(child.tag, '————', child.attrib, '————', child.text)
    return apsim
def Run(pathway):
    s = subprocess.Popen('D:\\Software\\APSIM\\Install\\APSIM710-r4220\\Model\\Apsim.exe' + ' ' + pathway)
    s.wait()
    pathway_sum = pathway.replace("apsim", "sum")
    os.remove(pathway_sum)
