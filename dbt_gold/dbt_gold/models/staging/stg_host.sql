select
    tournament_id, tournament_name, team_id, team_name, team_code, performance
from {{ source('raw', 'raw_host') }}