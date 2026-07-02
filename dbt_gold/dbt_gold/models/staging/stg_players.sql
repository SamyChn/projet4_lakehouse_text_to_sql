select
    player_id, family_name, given_name, birth_date,
    goal_keeper, defender, midfielder, forward,
    count_tournaments, player_wikipedia_link
from {{ source('raw', 'raw_players') }}