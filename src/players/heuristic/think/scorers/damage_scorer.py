

from poke_env.battle import Move, Pokemon

from players.heuristic.knowledge.pokemon_beliefs import PokemonBeliefs
from players.heuristic.think.configs.scores.offensive_move_scores import OffensiveMoveScores
from players.heuristic.think.configs.scores.self_switch_move_scores import SelfSwitchMoveScores
from players.heuristic.think.scorers.damage_calculator import calculate_damage
from players.heuristic.utils.pokemon_role import PokemonRole


def calculate_offensive_move_score(move: Move, active: Pokemon, opponent: Pokemon, opponent_beliefs: PokemonBeliefs, scoreConfig: OffensiveMoveScores):    
    damage = calculate_damage(move, active, opponent)
    damage_ratio = damage / opponent.max_hp
        
    effective_damage_ratio = min(damage_ratio, opponent.current_hp_fraction)
    score = effective_damage_ratio * 100.0 + damage_ratio * 25.0
    
    if active.base_stats["spe"] > opponent.base_stats["spe"] or move.priority >= 1:
        score += scoreConfig.OFFENSIVE_MOVE_ACTIVE_IS_QUICKER
    else:
        score += scoreConfig.OFFENSIVE_MOVE_ACTIVE_IS_SLOWER
    
    if damage_ratio >= opponent.current_hp_fraction:
        score += scoreConfig.OFFENSIVE_MOVE_KILL_CONFIRM
        if move.priority >= 1:
            score += scoreConfig.OFFENSIVE_MOVE_KILL_CONFIRM_PRIORITY
            
        score -= _calculate_move_safety_penalty(move)
    else:
        if opponent_beliefs.role == PokemonRole.DEFENSIVE and damage_ratio <= 0.15:
            score += scoreConfig.OFFENSIVE_MOVE_OPPONENT_IS_DEFENSIVE_LOW_DAMAGE_RATIO
        if opponent_beliefs.role == PokemonRole.BULKY and damage_ratio <= 0.25:
            score += scoreConfig.OFFENSIVE_MOVE_OPPONENT_IS_BULKY_LOW_DAMAGE_RATIO
        if opponent_beliefs.role == PokemonRole.OFFENSIVE and damage_ratio <= 0.35:
            score += scoreConfig.OFFENSIVE_MOVE_OPPONENT_IS_OFFENSIVE_LOW_DAMAGE_RATIO
        
    return score


def calculate_self_switch_move_score(move: Move, active: Pokemon, opponent: Pokemon, opponent_beliefs: PokemonBeliefs, scoreConfig: SelfSwitchMoveScores) -> float:
    score = scoreConfig.SELF_SWITCH_DEFAULT_SCORE
    best_move, best_move_score = determine_pokemon_best_move_with_score(active, opponent)
    
    if opponent.current_hp_fraction <= 0.2:
        if best_move != move:
            score += scoreConfig.SELF_SWITCH_OPPONENT_LOW_HP
        else:
            score += scoreConfig.SELF_SWITCH_OPPONENT_HIGH_HP
    
    damage = calculate_damage(move, active, opponent)
    if damage * 1.15 <= best_move_score:
        score += scoreConfig.SELF_SWITCH_BEST_MOVE_SCORE_LOW
    
    if opponent_beliefs.role == PokemonRole.DEFENSIVE:
        score += scoreConfig.SELF_SWITCH_OPPONENT_IS_DEFENSIVE
    
    return score


def determine_pokemon_best_move_with_score(pokemon: Pokemon, opponent: Pokemon) -> tuple[Move, int]:
    moves = [move for move in pokemon.moves.values()]
    best_move = moves[0]
    best_score = 0

    for move in moves:
        score = calculate_damage(move, pokemon, opponent)
        if score > best_score:
            best_move = move
            best_score = score
    
    return (best_move, best_score)


def _calculate_move_safety_penalty(move: Move) -> float:
    penalty = 0.0

    if move.accuracy is not None and move.accuracy < 1.0:
        penalty += ((1.0 - move.accuracy) * 0.4) * 100
    
    if move.recoil != 0.0:
        penalty += 8.0
    if move.self_boost is not None:
        for _, change in move.self_boost.items():
            if change < 0:
                penalty += abs(change) * 6.0

    return penalty