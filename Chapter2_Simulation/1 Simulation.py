#%%
import gc
import joblib
from APSIMs import Run
from APSIMs import Generate
from Global_variables import PATH
from Global_variables import LonLats
from Global_variables import creat_file


def Work_generate(lonlat):
    apsim = Generate(lonlat)
    apsim.write(PATH + f'\\2_Chapter2_Simulation\\{lonlat}.apsim')
    print(f'finished_{lonlat}')
    del apsim
def Work_run(lonlat):
    Run(PATH + f'\\2_Chapter2_Simulation\\{lonlat}.apsim')




# ++++++++++++ Generate APSIM files ++++++++++++
if __name__ == '__main__':
    lonlats = LonLats(region=[1,2,3,4,5])
    creat_file(PATH + f'\\2_Chapter2_Simulation')
    n_workers = 40
    results = joblib.Parallel(n_jobs=n_workers, backend='loky', verbose=10)(joblib.delayed(Work_generate)(i) for i in lonlats)
    gc.collect()



# ++++++++++++ Run APSIM files ++++++++++++
if __name__ == '__main__':
    lonlats = LonLats(region=[1,2,3,4,5])
    n_workers = 90
    results = joblib.Parallel(n_jobs=n_workers, backend='threading', verbose=10)(joblib.delayed(Work_run)(i) for i in lonlats)
    gc.collect()
