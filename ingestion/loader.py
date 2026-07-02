import pandas as pd
import requests


def load_source(source: dict):

    if source["type"] == "local_csv":
        return pd.read_csv(source["path"])

    if source["type"] == "csv":
        return pd.read_csv(source["url"])

    if source["type"] == "json":
        r = requests.get(source["url"])
        return pd.DataFrame(r.json())

    raise ValueError(f"Unknown type {source['type']}")