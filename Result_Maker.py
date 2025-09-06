# %%
# fid.close()
# %%

from pydsstools.heclib.dss import HecDss
from pydsstools.core import TimeSeriesContainer
import pandas as pd
import numpy as np
# import plotly
from plotly.graph_objs import Scatter, Layout
from plotly.subplots import make_subplots
import plotly.graph_objects as go

parameter = 'Flow'
units = 'cfs'

# eventList = ['TS_Bill', 'Hurricane_Katrina', 'Hurricane_Isaac']
dss_file = r"C:\Users\MBMcManus\OneDrive - Garver\Documents\Work\Lawton\HMS\Lawton_Stormwater_Master_Plan\Results_All.dss"

fid = HecDss.Open(fr"{dss_file}")
pathname_pattern = f'//*/FLOW-OBSERVED/*/15MINUTE/*/'
path_list = fid.getPathnameList(pathname_pattern,sort=1)

# path_list

# drop any pathnames that contain the string in any of the elements in the drop list.
drop_list = ['Ellsworth Inflow', 'Lawtonka Inflow', "Lake Ellsworth", "Lake Lawtonka", "RUN:010yr - SCS 24hr", "RUN:100yr - SCS 24hr"]
path_list = [path for path in path_list if not any(drop in path for drop in drop_list)]
path_list
# %%

gageList = []
DSSpaths_List = []
DSSpaths_List_sim = []

for path in path_list:
    
    pathSplit = path.split("/")
    gage = pathSplit[2]
    cPart = pathSplit[3]
    ePart = pathSplit[5]
    fPart = pathSplit[6]
    gageList.append(gage)
    
    # Remove d-part
    noDpartPath = f"//{gage}/{cPart}//{ePart}/{fPart}/"
    noDpartPath_sim = f"//{gage}/FLOW//{ePart}/{fPart}/"
    DSSpaths_List.append(noDpartPath)
    DSSpaths_List_sim.append(noDpartPath_sim)

# sort the lists alphabetically, and remove dups
gageList = sorted(list(set(gageList)))
DSSpaths_List = sorted(list(set(DSSpaths_List)))
DSSpaths_List_sim = sorted(list(set(DSSpaths_List_sim)))

DSSpaths_List_sim
# %%

# create a lookup for the titles of sims
sim_titles = {
    "June2021_Cal_Hyet": "June 2021 Calibration",
    "May2015_Val_Hyet": "May 2015 Validation",
    "Apr2025_Cal_Hyet": "April 2025 Calibration"

}

# %%
# Setup plotly subplot figure
fig = make_subplots(  
    rows=len(gageList), 
    cols=1, 
    # vertical_spacing=3,
    # padding = 
    # vertical_spacing=(1 / (n - 1)),
    subplot_titles=gageList,
    
)

for i, path_obs in enumerate(DSSpaths_List):
    print(f"Creating plot for: {path_obs}")
    # Create sim path based on FLOW-OBSERVED path.
    path_sim = path_obs.replace("FLOW-OBSERVED", "FLOW")

    # Make plot name = bPart
    pathSplit = path_obs.split("/")
    gage = pathSplit[2]
    sim = pathSplit[6].replace("RUN:", "")
    title = sim_titles.get(sim, sim)

    ts_obs = fid.read_ts(path_obs)
    ts_sim = fid.read_ts(path_sim)

    # setup dataframe of traces
    df_obs = pd.DataFrame()
    df_sim = pd.DataFrame()
    df_obs['Times_obs'] =  ts_obs.pytimes
    df_obs['Times_obs'] = df_obs['Times_obs'].dt.to_pydatetime()
    # format to a timestamp for plotly using strftime 2025-04-06 00:15:00
    df_obs['Times_obs'] = df_obs['Times_obs'].dt.strftime('%Y-%m-%d %H:%M:%S')
    print(df_obs['Times_obs'].head())
    df_obs['Values_obs'] = ts_obs.values
    df_obs['Missing_obs'] = ts_obs.nodata
    df_sim['Times_sim'] = ts_sim.pytimes
    df_sim['Times_sim'] = df_sim['Times_sim'].dt.to_pydatetime()
    df_sim['Times_sim'] = df_sim['Times_sim'].dt.strftime('%Y-%m-%d %H:%M:%S')
    df_sim['Values_sim'] = ts_sim.values
    df_sim['Missing_sim'] = ts_sim.nodata

    df_obs['Values_obs'] = np.where(df_obs['Missing_obs'], np.NaN, df_obs['Values_obs'])
    df_sim['Values_sim'] = np.where(df_sim['Missing_sim'], np.NaN, df_sim['Values_sim'])
    

    fig_iso = make_subplots(  
        rows=1, 
        cols=1, 
        # vertical_spacing=3,
        # padding = 
        # vertical_spacing=(1 / (n - 1)),
        # subplot_titles=gage
    )

    fig_iso.add_trace(
        go.Scatter(
            x=df_obs['Times_obs'], 
            y=df_obs['Values_obs'],
            name = f'{gage} Flow Observed',
            mode='lines',
            line=dict(color='black', dash='dot')
        ),
        row=1,
        col=1
    )
    fig_iso.add_trace(
        go.Scatter(
            x=df_sim['Times_sim'], 
            y=df_sim['Values_sim'],
            name = f'{gage} Flow Simulated',
            mode='lines',
            line=dict(color='#782f40')
        ),
        row=1,
        col=1
    )

    fig_iso.update_layout(
        height=1000, 
        width=2300,
        showlegend=True, 
        title_text=f"HMS {title} - {gage} {parameter} ({units})",
        font=dict(
            family='sans-serif', size=18
        ),
        template="seaborn",
        hoverlabel=dict(
            font=dict(
                family='sans-serif', size=14
            ),
            namelength=-1
        ),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.5,
            xanchor="center",
            x=0.5
        ),
    )

    # update the x-axis to only label every 6th hour tick (its 15minute data).
    fig_iso.update_xaxes(
        tickformat='%Y-%m-%d %H:%M',
    )

    # fig_iso.update_yaxes(automargin=True)
    # fig_iso.write_html(f"results/html/Lawton/{gage} Results.html")
    fig_iso.write_image(f"results/png/Lawton/{gage} {sim}.png")

fid.close()

# %%
