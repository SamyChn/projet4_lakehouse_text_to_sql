import os
from datetime import datetime
import pandas as pd

DATA_PATH = "/opt/airflow/data"


def load_local_folder():

    dfs = {}
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    for file in os.listdir(DATA_PATH):

        file_path = os.path.join(DATA_PATH, file)

        if file.endswith(".csv"):
            df = pd.read_csv(file_path)

        elif file.endswith(".json"):
            df = pd.read_json(file_path)

        else:
            continue

        dfs[file.split(".")[0]] = {
            "df": df,
            "source": "local",
            "timestamp": timestamp
        }

    return dfs