{{ config(materialized='table') }}
select distinct
    stadium_id,
    stadium_name,
    city_name,
    country_name
from {{ ref('stg_stadiums') }}
where stadium_id is not null