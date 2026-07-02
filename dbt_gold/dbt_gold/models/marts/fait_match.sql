{{ config(materialized='table') }}
select
    m.match_id,
    m.tournament_id,
    m.match_date,
    m.stage_name,
    m.group_name,
    m.group_stage,
    m.knockout_stage,
    m.stadium_id,
    m.home_team_id,
    m.away_team_id,
    m.home_team_score,
    m.away_team_score,
    m.extra_time,
    m.penalty_shootout,
    m.home_team_score_penalties,
    m.away_team_score_penalties,
    m.result,
    m.home_team_win,
    m.away_team_win,
    m.draw
from {{ ref('stg_matches') }} m