import pandas as pd
from sqlalchemy import create_engine

engine = create_engine("postgresql://app:app12345@localhost:5432/gold")

tables = ["goals", "groups", "host", "matches", "players", "teams", "stadiums"]

for t in tables:
    df = pd.read_csv(f"silver_exports/{t}_silver_export.csv")
    df.to_sql(f"raw_{t}", engine, if_exists="replace", index=False)
    print(f"raw_{t} chargée ({len(df)} lignes)")