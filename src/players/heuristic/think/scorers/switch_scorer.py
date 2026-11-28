
from poke_env.battle import Pokemon


def estimate_matchup(active: Pokemon, opponent: Pokemon):
    active_best_stab = max(opponent.damage_multiplier(t) for t in active.types if t)
    oppnent_best_stab = max(active.damage_multiplier(t) for t in opponent.types if t)

    score = active_best_stab - oppnent_best_stab

    if active.base_stats["spe"] > opponent.base_stats["spe"]:
        score += 0.1
    else:
        score -= 0.1

    score += 0.4 * (active.current_hp_fraction - opponent.current_hp_fraction)
    return score