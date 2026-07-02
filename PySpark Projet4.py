# Databricks notebook source
# 2) Lecture Bronze: bronze_to_silver — version Volume Unity Catalog
df_matches = spark.read.parquet("/Volumes/workspace/default/bronze_vol/07-02-2026-15-33-45_files_list/20260702_120033/matches.parquet")
df_groups = spark.read.parquet("/Volumes/workspace/default/bronze_vol/07-02-2026-15-33-45_files_list/20260702_120033/groups.parquet")
df_players = spark.read.parquet("/Volumes/workspace/default/bronze_vol/07-02-2026-15-33-45_files_list/20260702_120033/players.parquet")
df_goals = spark.read.parquet("/Volumes/workspace/default/bronze_vol/07-02-2026-15-33-45_files_list/20260702_120033/goals.parquet")
df_teams = spark.read.parquet("/Volumes/workspace/default/bronze_vol/07-02-2026-15-33-45_files_list/20260702_120033/teams.parquet")
df_host = spark.read.parquet("/Volumes/workspace/default/bronze_vol/07-02-2026-15-33-45_files_list/20260702_115309/host_countries.parquet")
df_stadiums = spark.read.parquet("/Volumes/workspace/default/bronze_vol/07-02-2026-15-33-45_files_list/20260702_115309/stadiums.parquet")

df_matches.printSchema()
df_matches.show(5)
df_groups.printSchema()
df_groups.show(5)
df_players.printSchema()
df_players.show(5)
df_goals.printSchema()
df_goals.show(5)
df_teams.printSchema()
df_teams.show(5)
df_host.printSchema()
df_host.show(5)
df_stadiums.printSchema()
df_stadiums.show(5)


# COMMAND ----------

spark.sql("CREATE SCHEMA IF NOT EXISTS workspace.silver")
from pyspark.sql import functions as F

df_goals_clean = (
    df_goals
    .dropDuplicates(["goal_id"])
    .filter(F.col("goal_id").isNotNull() & F.col("match_id").isNotNull())
    .filter(F.col("player_id").isNotNull())
    .withColumn("match_date", F.to_date("match_date"))
    .withColumn("minute_regulation", F.col("minute_regulation").cast("int"))
    .withColumn("minute_stoppage", F.col("minute_stoppage").cast("int"))
    .withColumn("shirt_number", F.col("shirt_number").cast("int"))
    .withColumn("home_team", F.col("home_team").cast("int"))
    .withColumn("away_team", F.col("away_team").cast("int"))
    .withColumn("own_goal", F.when(F.col("own_goal") == 1, True).otherwise(False))
    .withColumn("penalty", F.when(F.col("penalty") == 1, True).otherwise(False))
    .withColumn("family_name", F.trim("family_name"))
    .withColumn("given_name", F.trim("given_name"))
    .withColumn("match_period", F.trim("match_period"))
    .withColumn("match_name", F.trim("match_name"))
)

df_goals_clean.write.format("delta").mode("overwrite").saveAsTable("workspace.silver.goals")

df_groups_clean = (
    df_groups
    .dropDuplicates(["tournament_id", "stage_name", "group_name"])
    .filter(F.col("tournament_id").isNotNull())
    .withColumn("stage_number", F.col("stage_number").cast("int"))
    .withColumn("count_teams", F.col("count_teams").cast("int"))
)

df_groups_clean.write.format("delta").mode("overwrite").saveAsTable("workspace.silver.groups")

df_host_clean = (
    df_host
    .dropDuplicates(["tournament_id", "team_id"])
    .filter(F.col("tournament_id").isNotNull() & F.col("team_id").isNotNull())
    .withColumn("team_code", F.upper(F.trim("team_code")))
)

df_host_clean.write.format("delta").mode("overwrite").saveAsTable("workspace.silver.host")

bool_cols_matches = [
    "group_stage", "knockout_stage", "replayed", "replay",
    "extra_time", "penalty_shootout", "home_team_win", "away_team_win", "draw",
]

df_matches_clean = (
    df_matches.dropDuplicates(["match_id"])
    .filter(F.col("match_id").isNotNull() & F.col("tournament_id").isNotNull())
    .withColumn("match_date", F.to_date("match_date"))
    .withColumn("home_team_score", F.col("home_team_score").cast("int"))
    .withColumn("away_team_score", F.col("away_team_score").cast("int"))
    .withColumn("home_team_score_margin", F.col("home_team_score_margin").cast("int"))
    .withColumn("away_team_score_margin", F.col("away_team_score_margin").cast("int"))
    .withColumn("home_team_score_penalties", F.col("home_team_score_penalties").cast("int"))
    .withColumn("away_team_score_penalties", F.col("away_team_score_penalties").cast("int"))
    .withColumn("home_team_code", F.upper(F.trim("home_team_code")))
    .withColumn("away_team_code", F.upper(F.trim("away_team_code")))
)

for c in bool_cols_matches:
    df_matches_clean = df_matches_clean.withColumn(c, F.when(F.col(c) == 1, True).otherwise(False))

df_matches_clean.write.format("delta").mode("overwrite").saveAsTable("workspace.silver.matches")

bool_cols_players = ["goal_keeper", "defender", "midfielder", "forward"]

df_players_clean = (
    df_players
    .dropDuplicates(["player_id"])
    .filter(F.col("player_id").isNotNull())
    .withColumn("birth_date", F.try_to_date("birth_date"))
    .withColumn("count_tournaments", F.col("count_tournaments").cast("int"))
    .withColumn("family_name", F.trim("family_name"))
    .withColumn("given_name", F.trim("given_name"))
)

#for c in bool_cols_players:
#    df_players_clean = df_players_clean.withColumn(c, F.when(F.col(c) == 1, #True).otherwise(False))

# list_tournaments est probablement une chaîne séparée par virgules/pipes → on la garde en string
# mais on peut aussi l'exploser en array si utile pour l'analyse :
#df_players_clean = df_players_clean.withColumn(
#    "list_tournaments_array", F.split(F.col("list_tournaments"), r",\s*")
#)

df_players_clean.write.format("delta").mode("overwrite").saveAsTable("workspace.silver.players")

df_teams_clean = (
    df_teams
    .dropDuplicates(["team_id"])
    .filter(F.col("team_id").isNotNull())
    .withColumn("team_code", F.upper(F.trim("team_code")))
)

df_teams_clean.write.format("delta").mode("overwrite").saveAsTable("workspace.silver.teams")

df_stadiums_clean = (
    df_stadiums
    .dropDuplicates(["stadium_id"])
    .filter(F.col("stadium_id").isNotNull())
    .withColumn("stadium_name", F.upper(F.trim("stadium_name")))
    .withColumn("stadium_capacity", F.col("stadium_capacity").cast("int"))
)

df_stadiums_clean.write.format("delta").mode("overwrite").saveAsTable("workspace.silver.stadiums")

for t in ["goals", "groups", "host", "matches", "players", "teams", "stadiums"]:
    n = spark.table(f"workspace.silver.{t}").count()
    print(f"workspace.silver.{t}: {n} lignes")

# COMMAND ----------

tables = ["goals", "groups", "host", "matches", "players", "teams", "stadiums"]

for t in tables:
    spark.table(f"workspace.silver.{t}") \
        .toPandas() \
        .to_csv(f"/Volumes/workspace/default/bronze_vol/{t}_silver_export.csv", index=False)
    print(f"{t} exporté.")