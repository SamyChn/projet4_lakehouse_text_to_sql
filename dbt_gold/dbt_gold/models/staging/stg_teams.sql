select
    region_name, federation_name, team_id, team_name, team_code,
    count_matches, performance
from {{ source('raw', 'raw_teams') }}