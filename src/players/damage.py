from poke_env.battle import Move, MoveCategory, Pokemon, PokemonType

from players.heuristic.knowledge.threat_move import ThreatMove


def calculate_damage(
    move: Move | ThreatMove,
    attacker: Pokemon,
    defender: Pokemon,
    attacker_stats_known: bool = True,
    defender_stats_known: bool = False,
) -> float:
    if move.base_power == 0:
        return 0.0

    if move.type == PokemonType.GROUND and defender.item == "airballoon":
        return 0.0

    if move.category == MoveCategory.PHYSICAL:
        attack_key, defense_key = "atk", "def"
    else:
        attack_key, defense_key = "spa", "spd"

    attack_stat = _effective_stat(attacker, attack_key, attacker_stats_known)
    defense_stat = _effective_stat(defender, defense_key, defender_stats_known)

    base_damage = (
        ((2 * attacker.level / 5 + 2) * move.base_power * (attack_stat / defense_stat))
        / 50
    ) + 2

    stab = (
        1.5 if (attacker.type_1 == move.type or attacker.type_2 == move.type) else 1.0
    )
    type_multiplier = defender.damage_multiplier(move.type)

    damage = float(base_damage * stab * type_multiplier)
    if move.id == "knockoff" and defender.item is not None:
        damage *= 1.5

    return damage


def _effective_stat(pokemon: Pokemon, stat_key: str, known: bool) -> int:
    if known:
        stat = pokemon.stats.get(stat_key)
        if stat is None:
            stat = _estimate_stat(pokemon, stat_key)
    else:
        stat = _estimate_stat(pokemon, stat_key)

    boost = pokemon.boosts.get(stat_key, 0) if pokemon.boosts else 0
    return max(1, _apply_boost(stat, boost))


def _estimate_stat(pokemon: Pokemon, stat_key: str) -> int:
    return pokemon.base_stats.get(stat_key, 100) * 2 + 31 + 5


def _apply_boost(stat: int, boost: int) -> int:
    if boost >= 0:
        multiplier = (2 + boost) / 2.0
    else:
        multiplier = 2.0 / (2.0 - boost)

    return int(stat * multiplier)
