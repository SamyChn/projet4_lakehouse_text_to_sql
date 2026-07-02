select
    goal_id, tournament_id, tournament_name, match_id, match_date, stage_name, group_name,
    team_id, team_name, team_code,
    player_id, family_name, given_name, shirt_number,
    minute_regulation, minute_stoppage, match_period,
    own_goal, penalty
from {{ source('raw', 'raw_goals') }}