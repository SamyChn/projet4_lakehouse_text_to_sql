{{ config(materialized='table') }}
select
    g.goal_id,
    g.tournament_id,
    g.match_id,
    g.team_id,
    g.player_id,
    g.minute_regulation,
    g.minute_stoppage,
    g.match_period,
    g.own_goal,
    g.penalty
from {{ ref('stg_goals') }} g