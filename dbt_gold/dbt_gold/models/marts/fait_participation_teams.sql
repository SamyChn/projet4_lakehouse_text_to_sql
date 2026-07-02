{{ config(materialized='table') }}
select
    team_id,
    team_name,
    team_code,
    count_matches,
    federation_name,
    performance
from {{ ref('stg_teams') }}