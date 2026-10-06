#%%
import gc
import os
import joblib
import pickle
from APSIMs import Run
from pathlib import Path
from APSIMs import Generate
from Global_variables import PATH
from Global_variables import creat_file



def Samples():
    with open(PATH + f"\\4_Chapter4_Uncertainty\\1_Uncertainty\\Sum.pkl", 'rb') as f:
        l = pickle.load(f)
    tasks = []
    for lonlat, soil_list in l.items():
        for soil_ll in soil_list:
            tasks.append((lonlat, soil_ll))
    sim_dir = PATH + f"\\4_Chapter4_Uncertainty\\2_Simulation"
    apsim_files = set(f.stem for f in Path(sim_dir).glob('*.apsim'))
    task_names = set(f'{lonlat}_SoilID_{soil_ll}' for lonlat, soil_ll in tasks)
    missing = task_names - apsim_files 
    extra = apsim_files - task_names
    return tasks,missing,extra
def Jobs():
    sim_dir = PATH + f'\\4_Chapter4_Uncertainty\\2_Simulation1'
    tasks = [f.stem for f in Path(sim_dir).glob('*.apsim')]
    jobs_finished = [t for t in tasks if os.path.exists(f'{sim_dir}\\{t}.out')]
    jobs_undone   = [t for t in tasks if not os.path.exists(f'{sim_dir}\\{t}.out')]
    return tasks, jobs_finished, jobs_undone
def Work_generate(name):
    lonlat, soil_ll = name.split('_SoilID_')
    apsim = Generate(lonlat,soilid=soil_ll)
    apsim.write(PATH + f'\\4_Chapter4_Uncertainty\\2_Simulation1\\{name}.apsim')
    del apsim
def Work_run(name):
    Run(PATH + f'\\4_Chapter4_Uncertainty\\2_Simulation1\\{name}.apsim')



# ++++++++++++ Generate APSIMs ++++++++++++
if __name__ == '__main__':
    creat_file(PATH + f"\\4_Chapter4_Uncertainty\\2_Simulation1")
    tasks,missing,extra = Samples()
    joblib.Parallel(n_jobs=40, backend='loky', verbose=10)(
        joblib.delayed(Work_generate)(name) for name in missing  # tasks,missing
    )
    gc.collect()



# ++++++++++++ Run APSIMs ++++++++++++
if __name__ == '__main__':
    tasks, jobs_finished, jobs_undone = Jobs()
    joblib.Parallel(n_jobs=90, backend='threading', verbose=20)(
        joblib.delayed(Work_run)(i) for i in jobs_undone)
    gc.collect()