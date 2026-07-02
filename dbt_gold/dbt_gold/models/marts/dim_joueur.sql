{{ config(materialized='table') }}
select
    player_id,
    family_name,
    given_name,
    birth_date,
    goal_keeper,
    defender,
    midfielder,
    forward,
    count_tournaments
from {{ ref('stg_players') }}