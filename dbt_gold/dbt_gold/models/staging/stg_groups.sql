select
    tournament_id, tournament_name, stage_number, stage_name, group_name, count_teams
from {{ source('raw', 'raw_groups') }}