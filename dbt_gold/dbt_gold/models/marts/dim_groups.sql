{{ config(materialized='table') }}
select
    tournament_id,
    stage_number,
    stage_name,
    group_name,
    count_teams
from {{ ref('stg_groups') }}