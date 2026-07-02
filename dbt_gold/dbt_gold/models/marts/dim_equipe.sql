{{ config(materialized='table') }}
select distinct
    team_id,
    team_name,
    team_code
from (
    select home_team_id as team_id, home_team_name as team_name, home_team_code as team_code
    from {{ ref('stg_matches') }}
    union
    select away_team_id, away_team_name, away_team_code
    from {{ ref('stg_matches') }}
) t
where team_id is not null