from poke_env.battle import AbstractBattle, Pokemon, PokemonType, SideCondition

from players.damage import calculate_damage
from players.heuristic.knowledge.pokemon_beliefs import PokemonBeliefs
from players.heuristic.think.configs.scores.switch_scores import SwitchScores


def calculate_matchup_score(
    battle: AbstractBattle,
    pokemon_switch: Pokemon,
    opponent: Pokemon,
    opponent_beliefs: PokemonBeliefs,
    scoreConfig: SwitchScores,
) -> float:
    expected_ratio = 0.0
    for move, prob in opponent_beliefs.threat_distribution(opponent):
        dmg = calculate_damage(
            move,
            opponent,
            pokemon_switch,
            attacker_stats_known=opponent.stats is not None,
            defender_stats_known=True,
        )
        expected_ratio += prob * (dmg / pokemon_switch.max_hp)

    rock_chip = 0.0
    if (
        SideCondition.STEALTH_ROCK in battle.side_conditions
        and pokemon_switch.item != "heavy_duty_boots"
    ):
        rock_chip = (1.0 / 8.0) * pokemon_switch.damage_multiplier(PokemonType.ROCK)
    total_risk = min(1.0, expected_ratio + rock_chip)

    if total_risk <= 0.2:
        return scoreConfig.SWITCH_SWITCHED_CAN_TANK_EASILY
    else:
        return scoreConfig.SWITCH_SWITCHED_CANNOT_TANK_EASILY


def calculate_active_pokemon_boost_score(active_pokemon: Pokemon):
    score = 0.0
    if active_pokemon is not None and not active_pokemon.fainted:
        total_boosts = (
            sum(active_pokemon.boosts.values()) if active_pokemon.boosts else 0
        )
        if total_boosts > 0:
            score -= total_boosts * 15.0

    return score
