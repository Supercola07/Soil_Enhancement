#%%
import os
import subprocess
import pandas as pd
from Global_variables import PATH
import xml.etree.ElementTree as ET



def Mange1(density,row,sowdate,fer,irr):
    Init  = f"density = {density}\n"
    Init += f"row_space = {row}\n"
    Init += f"t1 = '{sowdate}'\n"
    Init += f"t2 = 2.99\n"
    Init += f"t3 = 4.49\n"
    Init += f"t4 = 4.99\n"
    Init += f"t5 = 5.49\n"
    Init += f"t6 = 5.79\n"
    Init += f"t7 = 6.99\n"
    Init += f"t8 = 7.29\n"
    Init += f"t9 = 7.99\n"
    Init += f"fer1 = {fer[0]}\n"
    Init += f"fer2 = {fer[1]}\n"
    Init += f"fer3 = {fer[2]}\n"
    Init += f"fer4 = {fer[3]}\n"
    Init += f"fer5 = {fer[4]}\n"
    Init += f"fer6 = {fer[5]}\n"
    Init += f"fer7 = {fer[6]}\n"
    Init += f"fer8 = {fer[7]}\n"
    Init += f"fer9 = {fer[8]}\n"
    Init += f"irr1 = {irr[0]}\n"
    Init += f"irr2 = {irr[1]}\n"
    Init += f"irr3 = {irr[2]}\n"
    Init += f"irr4 = {irr[3]}\n"
    Init += f"irr5 = {irr[4]}\n"
    Init += f"irr6 = {irr[5]}\n"
    Init += f"irr7 = {irr[6]}\n"
    Init += f"irr8 = {irr[7]}\n"
    Init += f"irr9 = {irr[8]}\n"
    Init += f"f1 = 0\n"
    Init += f"f2 = 0\n"
    Init += f"f3 = 0\n"
    Init += f"f4 = 0\n"
    Init += f"f5 = 0\n"
    Init += f"f6 = 0\n"
    Init += f"f7 = 0\n"
    Init += f"f8 = 0\n"
    Init += f"f9 = 0\n"
    Init += f"i1 = 0\n"
    Init += f"i2 = 0\n"
    Init += f"i3 = 0\n"
    Init += f"i4 = 0\n"
    Init += f"i5 = 0\n"
    Init += f"i6 = 0\n"
    Init += f"i7 = 0\n"
    Init += f"i8 = 0\n"
    Init += f"i9 = 0"
    return Init
def Mange2(base):
    start_of_day  = f"Run_off = runoff\n"
    start_of_day += f"{base['runoff']}irrigation apply amount = Run_off (mm)\n"
    start_of_day += f"if  today = date(t1) then\n"
    start_of_day += f"    maize sow plants = density, sowing_depth = 50, cultivar = {base['Region_name']}, row_spacing = row_space, crop_class = plant\n"
    start_of_day += f"    fertiliser apply amount = fer1 (kg/ha), depth = 50 (mm), type = 'urea_N'\n"
    start_of_day += f"    'irrigation' set irrigation_efficien_CY_ = 1.0\n"
    start_of_day += f"    'irrigation' apply amount = irr1 (mm)\n"
    start_of_day += f"endif\n"
    start_of_day += f"if (maize.stage >= t2) and f2=0 and i2=0 then\n"
    start_of_day += f"    fertiliser apply amount = fer2 (kg/ha), depth = 50 (mm), type = 'urea_N'\n"
    start_of_day += f"    'irrigation' set irrigation_efficien_CY_ = 1.0\n"
    start_of_day += f"    'irrigation' apply amount = irr2 (mm)\n"
    start_of_day += f"    f2=1\n"
    start_of_day += f"    i2=1\n"
    start_of_day += f"endif\n"
    start_of_day += f"if (maize.stage >= t3) and f3=0 and i3=0 then\n"
    start_of_day += f"    fertiliser apply amount = fer3 (kg/ha), depth = 50 (mm), type = 'urea_N'\n"
    start_of_day += f"    'irrigation' set irrigation_efficien_CY_ = 1.0\n"
    start_of_day += f"    'irrigation' apply amount = irr3 (mm)\n"
    start_of_day += f"    f3=1\n"
    start_of_day += f"    i3=1\n"
    start_of_day += f"endif\n"
    start_of_day += f"if (maize.stage >= t4) and f4=0 and i4=0 then\n"
    start_of_day += f"    fertiliser apply amount = fer4 (kg/ha), depth = 50 (mm), type = 'urea_N'\n"
    start_of_day += f"    'irrigation' set irrigation_efficien_CY_ = 1.0\n"
    start_of_day += f"    'irrigation' apply amount = irr4 (mm)\n"
    start_of_day += f"    f4=1\n"
    start_of_day += f"    i4=1\n"
    start_of_day += f"endif\n"
    start_of_day += f"if (maize.stage >= t5) and f5=0 and i5=0 then\n"
    start_of_day += f"    fertiliser apply amount = fer5 (kg/ha), depth = 50 (mm), type = 'urea_N'\n"
    start_of_day += f"    'irrigation' set irrigation_efficien_CY_ = 1.0\n"
    start_of_day += f"    'irrigation' apply amount = irr5 (mm)\n"
    start_of_day += f"    f5=1\n"
    start_of_day += f"    i5=1\n"
    start_of_day += f"endif\n"
    start_of_day += f"if (maize.stage >= t6) and f6=0 and i6=0 then\n"
    start_of_day += f"    fertiliser apply amount = fer6 (kg/ha), depth = 50 (mm), type = 'urea_N'\n"
    start_of_day += f"    'irrigation' set irrigation_efficien_CY_ = 1.0\n"
    start_of_day += f"    'irrigation' apply amount = irr6 (mm)\n"
    start_of_day += f"    f6=1\n"
    start_of_day += f"    i6=1\n"
    start_of_day += f"endif\n"
    start_of_day += f"if (maize.stage >= t7) and f7=0 and i7=0 then\n"
    start_of_day += f"    fertiliser apply amount = fer7 (kg/ha), depth = 50 (mm), type = 'urea_N'\n"
    start_of_day += f"    'irrigation' set irrigation_efficien_CY_ = 1.0\n"
    start_of_day += f"    'irrigation' apply amount = irr7 (mm)\n"
    start_of_day += f"    f7=1\n"
    start_of_day += f"    i7=1\n"
    start_of_day += f"endif\n"
    start_of_day += f"if (maize.stage >= t8) and f8=0 and i8=0 then\n"
    start_of_day += f"    fertiliser apply amount = fer8 (kg/ha), depth = 50 (mm), type = 'urea_N'\n"
    start_of_day += f"    'irrigation' set irrigation_efficien_CY_ = 1.0\n"
    start_of_day += f"    'irrigation' apply amount = irr8 (mm)\n"
    start_of_day += f"    f8=1\n"
    start_of_day += f"    i8=1\n"
    start_of_day += f"endif\n"
    start_of_day += f"if (maize.stage >= t9) and f9=0 and i9=0 then\n"
    start_of_day += f"    fertiliser apply amount = fer9 (kg/ha), depth = 50 (mm), type = 'urea_N'\n"
    start_of_day += f"    'irrigation' set irrigation_efficien_CY_ = 1.0\n"
    start_of_day += f"    'irrigation' apply amount = irr9 (mm)\n"
    start_of_day += f"    f9=1\n"
    start_of_day += f"    i9=1\n"
    start_of_day += f"endif"
    return start_of_day
def Generate(sid,lonlat,region,lon,lat,year,an=None,sw=None,density=None,row=None,sowdate=None,nt=None,it=None):
    base = {}
    base['Region'] = region
    base['Region_name'] = ['NEC','NWC','NCP','SWC','SEC'][region-1]
    base['Lon'] = lon
    base['Lat'] = lat
    soil = pd.read_csv(f'D:\\APSIM_Database_0.1deg\\2.Soil\\{lonlat}.csv', header=0)
    soilwater = pd.read_csv(f'D:\\APSIM_Database_0.1deg\\3.Soil_Moisture\\{lonlat}.csv', header=0)
    if an is None:
        pass
    else:
        soil['NO3_N_kgha'] = an
        soil['NH4_N_kgha'] = an
    if sw is None:
        index = soilwater[(soilwater['year']==year)&(soilwater['month']==1)].index
        soil['SW'] = soilwater.loc[index,'Depth_1':'Depth_8'].values[0]
    else:
        soil['SW'] = sw
    apsim = ET.ElementTree(file=PATH+f'\\1_Chapter1_CV\\1_Standard\\Standard_region{base["Region"]}.apsim')
    root = apsim.getroot()
    root[0].attrib = {'name': f'SID_{sid}'}
    root[0][0][0].text = f'D:\\APSIM_Database_0.1deg\\1.MET\\{lonlat}.met'
    root[0][1][0].text = f'01/01/{year}'
    root[0][1][1].text = f'31/12/{year}'
    root[0][4][1][1].text = str(base['Lon'])
    root[0][4][1][2].text = str(base['Lat'])
    for u in range(0,8):
        root[0][4][1][4][1][u].text = str(soil.loc[u,'BD(g/cm3)'])[0:5]
        root[0][4][1][4][2][u].text = str(soil.loc[u,'AirDry(mm/mm)'])[0:5]
        root[0][4][1][4][3][u].text = str(soil.loc[u,'LL(mm/mm)'])[0:5]
        root[0][4][1][4][4][u].text = str(soil.loc[u,'DUL(mm/mm)'])[0:5]
        root[0][4][1][4][5][u].text = str(soil.loc[u,'SAT(mm/mm)'])[0:5]
        root[0][4][1][4][6][u].text = str(soil.loc[u,'KS(mm/day)'])[0:5]
        root[0][4][1][4][7][1][u].text = str(soil.loc[u,'LL(mm/mm)'])[0:5]
        root[0][4][1][5][0].text = str(soil.loc[u,'CONA'])[0:5]
        root[0][4][1][5][1].text = str(soil.loc[u,'U'])[0:5]
        root[0][4][1][5][6].text = str(soil.loc[u,'Diff_const'])[0:5]
        root[0][4][1][5][7].text = str(soil.loc[u,'Diff_slope'])[0:5]
        root[0][4][1][5][8].text = str(soil.loc[u,'Ablbedo'])[0:5]
        root[0][4][1][5][9].text = str(soil.loc[u,'Runoff_curve'])[0:5]
        root[0][4][1][5][10].text = str(soil.loc[u,'CNRed'])[0:5]
        root[0][4][1][5][11].text = str(soil.loc[u,'CNCov'])[0:5]
        root[0][4][1][5][17][u].text = str(soil.loc[u,'SWCON'])[0:5]
        root[0][4][1][6][1][u].text = str(soil.loc[u,'NO3_N_kgha'])[0:5]
        root[0][4][1][6][2][u].text = str(soil.loc[u,'NH4_N_kgha'])[0:5]
        root[0][4][1][6][3][u].text = str(soil.loc[u,'SW'])[0:5]
        root[0][4][1][6][4][u].text = str(soil.loc[u,'SOC(%)'])[0:5]
        root[0][4][1][6][5][u].text = str(soil.loc[u,'pH'])[0:5]
        root[0][4][1][7][3][u].text = str(soil.loc[u,'pH'])[0:5]
        root[0][4][1][7][4][u].text = str(soil.loc[u,'CEC(cmol/kg)'])[0:5]
        root[0][4][1][7][5][u].text = str(soil.loc[u,'Sand(%)'])[0:5]
        root[0][4][1][7][6][u].text = str(soil.loc[u,'Silt(%)'])[0:5]
        root[0][4][1][7][7][u].text = str(soil.loc[u,'Clay(%)'])[0:5]
        root[0][4][1][8][5][u].text = str(soil.loc[u,'AP(ppm)'])[0:5]
        root[0][4][1][9][1].text = str(soil.loc[u, 'Root(kg/ha)'])[0:5]
        root[0][4][1][9][2].text = str(soil.loc[0, 'C/N'])[0:5]
        root[0][4][1][9][6][u].text = str(soil.loc[u,'SOC(%)'])[0:5]
    root[0][4][4][0][0].text = PATH + '\\1_Chapter1_CV\\1_Standard\\Maize.xml'
    if density is None:
        density = 6.5
    if row is None:
        row = 600
    Init = Mange1(density,row,sowdate,nt,it)
    start_of_day = Mange2(base)
    root[0][4][5][0][0][0].text = Init
    root[0][4][5][0][1][0].text = start_of_day
    # for child in root[0][4][5][0][1]:
    #     print(child.tag, '————', child.attrib, '————', child.text)
    return apsim
def Run(pathway):
    s = subprocess.Popen('D:\\Software\\APSIM\\Install\\APSIM710-r4220\\Model\\Apsim.exe' + ' ' + pathway,
                         stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL,)
    s.wait()
    pathway_sum = pathway.replace("apsim", "sum")
    os.remove(pathway_sum)