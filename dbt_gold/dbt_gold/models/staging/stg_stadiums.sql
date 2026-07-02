select
    stadium_id, stadium_name, city_name, country_name, stadium_capacity, stadium_wikipedia_link
from {{ source('raw', 'raw_stadiums') }}