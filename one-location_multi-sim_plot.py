# this script will take a single location and plot multiple simulations on the same plot
# use plotly to create plots with varying f-parts
# %%
from pydsstools.heclib.dss import HecDss
from pydsstools.core import TimeSeriesContainer
import pandas as pd
import numpy as np
# import plotly
from plotly.graph_objs import Scatter, Layout
from plotly.subplots import make_subplots
import plotly.graph_objects as go
import plotly.express as px
# %%
dss_file = r"C:\Users\MBMcManus\OneDrive - Garver\Documents\Work\Lawton\HMS\Lawton_Stormwater_Master_Plan\Results_All.dss"

# set the b-part location to plot
bPart = "Wolf Creek SB_1"
sims = {
    "SCS 100yr 24hr": "RUN:100yr - SCS 24hr",
    "NRCS MSE 100yr 24hr": "RUN:100yr - Hypoth HMS Pattern",
    "Atlas 14 1st Quartile 10% 100yr 24hr": "RUN:100yr - Hypoth Q1 10p"
}

# we're only using FLOW as the param
cPart = "FLOW"
ePart = "15MINUTE"

# %%
# open the dss file and get the catalog
fid = HecDss.Open(dss_file)
pathname_pattern = f'//{bPart}/{cPart}/*/{ePart}/*/'
path_list = fid.getPathnameList(pathname_pattern,sort=1)
# path_list

# drop and paths in path_list that don't match the sims dictionary values
path_list = [path for path in path_list if any(sim in path for sim in sims.values())]
path_list
# %%
gageList = []
DSSpaths_List = []

for path in path_list:
    
    pathSplit = path.split("/")
    gage = pathSplit[2]
    cPart = pathSplit[3]
    ePart = pathSplit[5]
    fPart = pathSplit[6]
    
    # Remove d-part
    noDpartPath = f"//{gage}/{cPart}//{ePart}/{fPart}/"
    DSSpaths_List.append(noDpartPath)
# sort the lists alphabetically, and remove dups
DSSpaths_List = sorted(list(set(DSSpaths_List)))

DSSpaths_List
# %%
# read in the data for each path into a dataframe using pydsstools
df_list = []
for path in DSSpaths_List:
    # get f-part
    fPart = path.split("/")[6]
    # get key of sims dictionary
    sim_name = [key for key, value in sims.items() if value == fPart]
    ts = fid.read_ts(path)
    df = pd.DataFrame()
    df[f"{sim_name[0]}_times"] = ts.pytimes
    df[f"{sim_name[0]}_times"] = df[f"{sim_name[0]}_times"].dt.to_pydatetime()
    df[f"{sim_name[0]}_values"] = ts.values
    df_list.append(df)

# merge all the dataframes in df_list into a single dataframe
df_merged = pd.concat(df_list, axis=1)
df_merged

# %%
# drop all but th
# %%
# replace any number less than -3e+38 with NaN
df_merged = df_merged.applymap(lambda x: np.nan if isinstance(x, (int, float)) and x < -9999 else x)
df_merged

# %%
# fill missing values of any time column with the next sim's time column
for i in range(len(sims)-1):
    col_current = f"{list(sims.keys())[i]}_times"
    col_next = f"{list(sims.keys())[i+1]}_times"
    # Only fill missing values in col_current with col_next
    df_merged[col_current] = df_merged[col_current].where(df_merged[col_current].notna(), df_merged[col_next])
df_merged

# %%
# Rename the first time column to "Times" and drop the other time columns
df_merged = df_merged.rename(columns={f"{list(sims.keys())[0]}_times": "Times"})
df_merged = df_merged.drop(columns=[f"{sim}_times" for sim in list(sims.keys())[1:]])
# set the index to the Times column
df_merged = df_merged.set_index("Times")
df_merged
# %%
# Plot each sim on the same plot
fig = go.Figure()
for sim in sims.keys():
    fig.add_trace(go.Scatter(x=df_merged.index, y=df_merged[f"{sim}_values"], mode='lines', name=sim))
fig.update_layout(
    title=f"Flow Comparison for Temporal Distributions at Wolf Creek in Lawton, OK",
    xaxis_title="Datetime",
    yaxis_title="Flow (cfs)",
    legend_title="Distribution",
    font=dict(
        size=32,
    ),
    # reverse the legend order
    legend=dict(
        traceorder="reversed"
    )
)

# Use a good color scale for 3 colors
# Use a colorblind safe palette for 3 colors, but make the blue a little darker
colors = px.colors.qualitative.Safe[:3]
# Override the blue with a darker shade
colors[0] = "#1f2a7c"  # Darker blue
# update the traces with the colors
for i, sim in enumerate(sims.keys()):
    fig.data[i].update(line=dict(color=colors[i], width=4))
    fig.data[i].name = sim



# write the figure to a html file
fig.write_html("one_location_multi_sim_plot.html")
# %%
