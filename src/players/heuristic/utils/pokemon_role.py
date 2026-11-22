
from enum import Enum
import math

from poke_env.battle import Pokemon


class PokemonRole(Enum):
    DEFENSIVE = 1
    BULKY     = 2
    OFFENSIVE = 3


def calculate_pokemon_role(pokemon: Pokemon) -> PokemonRole:
    """
        Calculate PokemonRole based its base statistics.
        Formula used:
            - Offensive: Max(ATK, SP.A) + SPE * 0.2
            - Defensive: sqrt( HP * ( (DEF + SP.D) / 2 ) )
    """
    stats = pokemon.base_stats
    offensive_score = max(stats["atk"], stats["spa"]) + (stats["spe"] * 0.2)
    defensive_score = math.sqrt(
        ( stats["hp"] * ((stats["def"] + stats["spd"]) / 2) )
    )
    
    ratio = offensive_score / defensive_score
    
    if ratio > 1.1:
        return PokemonRole.OFFENSIVE
    elif ratio < 0.9:
        return PokemonRole.DEFENSIVE
    return PokemonRole.BULKY