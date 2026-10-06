#%%
import numpy as np
import pandas as pd
from Global_variables import PATH
from IPython.display import display



def Fig5_Table():
     df = pd.DataFrame(columns=[1,2,3,4,5,'china'],index=['no_ol','no_eh','no_delta','no_delta%',
                                                          'sd_loss','sd_loss%','sd_delta','sd_delta%',
                                                          'ed_loss','ed_loss%','ed_delta','ed_delta%'])
     data = pd.read_csv(PATH + f'\\3_Chapter3_Soil_Simulation\\6_Drought_Tables\\yield.csv', header=0)
     data.iloc[:,5:] = data.iloc[:,5:]/1000
     for v in ['no','sd','ed']:
          data[f'{v}_loss'] = data[f'no_ol']-data[f'{v}_ol']
          data[f'{v}_delta'] = data[f'{v}_eh']-data[f'{v}_ol']
     # ++++ no ++++
     for i in [1,2,3,4,5,'china']:
          if i == 'china':
               d = data.copy()
               d = d[d['Lon_Lat'] != d['Eh_SoilID']]
          else:
               d = data[data['Region']==i].copy()
               d = d[d['Lon_Lat'] != d['Eh_SoilID']]
          ol = d[f'no_ol'].values
          eh = d[f'no_eh'].values
          gains = d[f'no_delta'].values
          increase = np.mean(eh)-np.mean(ol)
          df.loc[f'no_ol',i] = f'{np.mean(ol):.2f} ({np.std(ol):.2f})'
          df.loc[f'no_eh',i] = f'{np.mean(eh):.2f} ({np.std(eh):.2f})'
          df.loc[f'no_delta',i] = f'+{increase:.2f} ({np.std(gains):.2f})'
          df.loc[f'no_delta%',i] = f'+{increase/np.mean(ol)*100:.1f}%'
     # ++++ sd & ed ++++
     display(data.head(10))
     for i in [1,2,3,4,5,'china']:
          if i == 'china':
               org = data.copy()
               d = data[data['Lon_Lat'] != data['Eh_SoilID']].copy()
          else:
               org = data[data['Region']==i].copy()
               d = data[data['Region']==i].copy()
               d = d[d['Lon_Lat'] != d['Eh_SoilID']]
          for v in ['sd','ed']:
               # ++ loss ++
               no_ol = org[f'no_ol'].values
               loss = org[f'{v}_loss'].values
               df.loc[f'{v}_loss',i] = f'-{np.mean(loss):.2f} ({np.std(loss):.2f})'
               df.loc[f'{v}_loss%',i] = f'-{np.mean(loss)/np.mean(no_ol)*100:.1f}%'
               # ++ gains ++
               ol = d[f'{v}_ol'].values
               eh = d[f'{v}_eh'].values
               gains = d[f'{v}_delta'].values
               increase = np.mean(eh)-np.mean(ol)
               df.loc[f'{v}_delta',i] = f'+{increase:.2f} ({np.std(gains):.2f})'
               df.loc[f'{v}_delta%',i] = f'+{increase/np.mean(loss)*100:.1f}%'
     df.reset_index(inplace=True,drop=False)
     df.columns = ['Information','NEC','NWC','NCP','SWC','SEC','Study area']
     df.insert(0, 'Drought', ['Non-drought years','Non-drought years','Non-drought years','Non-drought years',
                              'Slight drought years','Slight drought years','Slight drought years','Slight drought years',
                              'Extreme drought years','Extreme drought years','Extreme drought years','Extreme drought years'])
     df['Information'] = ['orighl yield (t ha-1)','yield with optimal soil (t ha-1)','yield increases1 (t ha-1)','yield increases1 (%)',
                          'yield loss (t ha-1)','yield loss* (%)','yield increases2 (t ha-1)','yield increases2 (%)',
                          'yield loss (t ha-1)','yield loss* (%)','yield increases2 (t ha-1)','yield increases2 (%)',]
     df.to_csv(PATH + f"\\Figures\\Fig.5\\Fig.5_table.csv", header=True, sep=',',index=False)
     display(df)



# ++++++++++++ Table for Fig.5 ++++++++++++
if __name__ == '__main__':
    Fig5_Table()