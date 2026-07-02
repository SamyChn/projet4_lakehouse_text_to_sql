import pandas as pd
from datetime import datetime


def load_github_sources():

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    return {
        "github_matches": {
            "df": pd.read_csv(
                "https://datahub.io/football/worldcup/r/matches.csv"
            ),
            "source": "github",
            "timestamp": timestamp
        },

        "github_goals": {
            "df": pd.read_csv(
                "https://datahub.io/football/worldcup/r/goals.csv"
            ),
            "source": "github",
            "timestamp": timestamp
        },

        "github_teams": {
            "df": pd.read_csv(
                "https://datahub.io/football/worldcup/r/teams.csv"
            ),
            "source": "github",
            "timestamp": timestamp
        },
    }