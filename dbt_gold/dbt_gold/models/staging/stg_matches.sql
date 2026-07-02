select
    match_id, tournament_id, tournament_name, match_name, stage_name, group_name,
    group_stage, knockout_stage, match_date, stadium_id, stadium_name, city_name, country_name,
    home_team_id, home_team_name, home_team_code,
    away_team_id, away_team_name, away_team_code,
    home_team_score, away_team_score,
    extra_time, penalty_shootout,
    home_team_score_penalties, away_team_score_penalties,
    result, home_team_win, away_team_win, draw
from {{ source('raw', 'raw_matches') }}