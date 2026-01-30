# This skript evaluates the filled out templates in the Evaluated folder the results are stored as pictures in the results folder
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# import all xlsx files as datframes and store them on a dict wih the filename as key
dsm_results = Path("DSM_Matrices")/"Evaluated"
#dsm_results = Path("DSM_Matrices")/"Templates"

dsm_Paths = [p for p in dsm_results.glob("*.csv")]          # Path-Objekte

dsm_dict={}
for path in dsm_Paths:
    df = pd.read_csv(path, index_col=0)
    dsm_dict[path.stem]={}
    dsm_dict[str(path.stem)]["rawresult"]=df
    dsm_dict[str(path.stem)]["PPR_submodel"]= path.stem.split("_")[0]
    dsm_dict[path.stem]["Matched_Model"]= path.stem.split("_",1)[1] if "_" in path.stem else ""
    dsm_dict[path.stem]["Evaluation"]={}


# Generate sumarizing value per imported dataframe 
# add up numbers in tables and normalize them by the number of classes, exclude empty fields
# store the value under the dataframe dict as Evaluation_results key format 
# {Evaluation: {
#   "PPR_sub"model:"", 
#   "Matched_Model":"", 
#   "Number_of_classes": "", 
#   "Number of notevaluated fields":"",
#   "Sum_of_fileds":
#   "Sum of fields normalized (excluded emtpy fields)":
#   "ResultDataframe per requirement":
#   "Result as single value between 0-1"
#   }}
# generate PPR submodel dsm for every model

for key in dsm_dict.keys():
    df=dsm_dict[key]["rawresult"]
    # add up numbers in tables and normalize them by the number of classes, exclude empty fields
    df_eval = pd.DataFrame(index=df.index)
    # Average per requirement while ignoring empty (NaN) cells
    row_sum = df.sum(axis=1, numeric_only=True, skipna=True)
    row_count = df.count(axis=1)  # counts non‑NaN cells per row
    df_eval[dsm_dict[key]["Matched_Model"]] = row_sum #/ row_count.replace(0, np.nan)
    dsm_dict[key]["Evaluation"]["Result_per_Requirement"]=df_eval
    # Use nan-safe sum so empty cells don't zero out the total
    dsm_dict[key]["Evaluation"]["Result_over_all_req"]= np.nansum(df.to_numpy())
    dsm_dict[key]["Evaluation"]["number_of_empty_fields"]=df.isna().sum().sum()
    dsm_dict[key]["Evaluation"]["number_of_fields"]=df.size
    dsm_dict[key]["Evaluation"]["normalized_result"]= dsm_dict[key]["Evaluation"]["Result_over_all_req"] / (dsm_dict[key]["Evaluation"]["number_of_fields"]-dsm_dict[key]["Evaluation"]["number_of_empty_fields"])

# generate evaluation dataframes per ppr submodel
submodel_dict={}
for key in dsm_dict.keys():
    if dsm_dict[key]["PPR_submodel"] not in submodel_dict:
        submodel_dict[dsm_dict[key]["PPR_submodel"]]=dsm_dict[key]["Evaluation"]["Result_per_Requirement"]
    else:
        submodel_dict[dsm_dict[key]["PPR_submodel"]]=pd.concat([submodel_dict[dsm_dict[key]["PPR_submodel"]],(dsm_dict[key]["Evaluation"]["Result_per_Requirement"])],axis=1)

# generate overall dsm 
overall_dsm={}

for key in dsm_dict.keys():
    PPR_submodel=dsm_dict[key]["PPR_submodel"]
    Matched_model=dsm_dict[key]["Matched_Model"]
    result_norm=dsm_dict[key]["Evaluation"]["normalized_result"]
    if PPR_submodel not in overall_dsm: overall_dsm[PPR_submodel] = {}
    overall_dsm[PPR_submodel][Matched_model]=result_norm

overall_dsm_df= pd.DataFrame.from_dict(overall_dsm, orient="index")

order= ["Product","Process","Recource","Transformation","Capability","Operation"]
overall_dsm_df = overall_dsm_df.reindex(order)
col_sum=overall_dsm_df.sum(numeric_only=True)
overall_dsm_df=overall_dsm_df[col_sum.sort_values(ascending=False).index]

i=1
# store the evaluation results in the corresponding datagrame fields
# Store resultas as pictures with numbers and with collorcoding
# picutres are one for every ppr submodel and one overal picture

def plot_heatmap(df, title="overall_heatmap", cmap="YlGnBu", vmin=0.0, vmax=1.0, fmt=".3f"):
    plt.figure(figsize=(6, 4))
    ax = sns.heatmap(
        df,
        annot=True,           # Werte einblenden
        fmt=fmt,
        cmap=cmap,
        vmin=0,
        vmax=1,
        linewidths=0.5,
        linecolor="white",
        cbar_kws={"label": "Score"}
    )
    ax.set_title(title)
    plt.tight_layout()
    return ax  

for key in submodel_dict.keys():
    ax = plot_heatmap(submodel_dict[key],title=f"{key}_heatmap")
    #plt.show()
    ax.figure.savefig(f"DSM_Matrices/Results/heatmap_{key}.png", dpi=200, bbox_inches="tight")


ax = plot_heatmap(overall_dsm_df)
plt.show()     
ax.figure.savefig("DSM_Matrices/Results/heatmap_overall.png", dpi=200, bbox_inches="tight")
