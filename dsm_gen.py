import json
from pathlib import Path
import pandas as pd
import numpy as np

# Skript inputs the defined Requirements from the PPR Reqirements File and the Classes in the Models Folder

# Import PPR Json
PPR_Req_Path = Path("PPR")/"PPR_requirements.json"
with PPR_Req_Path.open(encoding="utf-8") as f:
    PPR_Req: dict = json.load(f)

# Import Model classes json files

# get Pathes of every json in models
models_dir = Path("Models")
json_paths = [p for p in models_dir.glob("*.json")]          # Path-Objekte


model_classes = {}

for path in json_paths:
    with path.open(encoding="utf-8") as f:
        model_req : dict =json.load(f)
        model_classes [next(iter(model_req))] = model_req[next(iter(model_req))]

# generate dataframes and safe them as csv
dsm_template_dict={}

for PPR_submodel in PPR_Req.keys():
    rows = PPR_Req[PPR_submodel]
    for model_name in model_classes.keys():
        cols = model_classes[model_name]
        df = pd.DataFrame(index=rows, columns=cols)
        dsm_template_name = str(PPR_submodel) + "_" + str(model_name)
        
#       fill df with rand values for testing
#        df[:] = np.random.rand(*df.shape)

        dsm_template_dict[dsm_template_name] = df

# safe templates as excel files
template_dir = Path("Templates")
for template in dsm_template_dict.keys():
    save_path= Path("DSM_Matrices")/"Templates"/str(template + ".csv")
    dsm_template_dict[template].to_csv(save_path)
