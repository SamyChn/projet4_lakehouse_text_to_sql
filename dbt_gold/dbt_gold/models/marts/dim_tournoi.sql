{{ config(materialized='table') }}
select distinct
    tournament_id,
    tournament_name
from {{ ref('stg_matches') }}