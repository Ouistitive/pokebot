
from poke_env.battle import Move, Pokemon, PokemonType, Status

from players.heuristic.knowledge.pokemon_beliefs import PokemonBeliefs
from players.heuristic.think.configs.scores.boost_move_scores import BoostMoveScores
from players.heuristic.think.configs.scores.heal_move_scores import HealMoveScores
from players.heuristic.think.configs.scores.status_move_scores import StatusMoveScores
from players.heuristic.utils.pokemon_role import PokemonRole


def calculate_heal_move_score(move: Move, active: Pokemon, opponent: Pokemon, scoreConfig: HealMoveScores) -> float:
    if move.heal == 0:
        return 0.0
    
    score = scoreConfig.HEAL_MOVE_DEFAULT_SCORE
    
    if active.current_hp_fraction <= 0.5:
        score += scoreConfig.HEAL_MOVE_ACTIVE_HAS_BELOW_HALF_HP * (1.0 - active.current_hp_fraction)
    else:
        score += scoreConfig.HEAL_MOVE_ACTIVE_HAS_ABOVE_HALF_HP
    
    if opponent.base_stats["spe"] < active.base_stats["spe"]:
        score += scoreConfig.HEAL_MOVE_ACTIVE_IS_QUICKER

    return score


def calculate_boost_move_score(move: Move, active: Pokemon, opponent_beliefs: PokemonBeliefs, opponent_team: list[Pokemon], scoreConfig: BoostMoveScores) -> float:
    boosts = move.boosts
    if boosts is None:
        return 0.0
    
    score = scoreConfig.BOOST_MOVE_DEFAULT_SCORE
    
    if opponent_beliefs.role == PokemonRole.DEFENSIVE:
        score += scoreConfig.BOOST_MOVE_OFFENSIVE_OPPONENT_IS_DEFENSIVE
    
    if active.current_hp_fraction < 0.4:
        score += scoreConfig.BOOST_MOVE_ACTIVE_HAS_LOW_HP
    
    # If the boost is offensive (e.g. dragon dance, calm mind, sword dance...)
    if "atk" in boosts or "spa" in boosts:
        # Avoid setup when it's still too early (i.e. opponent HP are high)
        for opponent in opponent_team:
            if opponent.current_hp_fraction <= 0.4:
                score += scoreConfig.BOOST_MOVE_OFFENSIVE_OPPONENT_TEAM_HAS_LOW_HP
            elif opponent.current_hp_fraction >= 0.7:
                score += scoreConfig.BOOST_MOVE_OFFENSIVE_OPPONENT_TEAM_HAS_HIGH_HP
        
        setup_atk = boosts.get("atk", 0)
        setup_spa = boosts.get("spa", 0)
        
        score -= (setup_atk * 10 + setup_spa * 10)
    
    if "def" in boosts or "spd" in boosts:
        if active.current_hp_fraction >= 0.7:
            score += scoreConfig.BOOST_MOVE_DEFENSIVE_ACTIVE_HAS_HIGH_HP
        else:
            score += scoreConfig.BOOST_MOVE_DEFENSIVE_ACTIVE_HAS_LOW_HP
    
    return score


def calculate_status_move_score(move: Move, active: Pokemon, opponent: Pokemon, scoreConfig: StatusMoveScores) -> float:
    if not move.status:
        return 0.0
    
    score = scoreConfig.STATUS_MOVE_DEFAULT_SCORE
    
    if opponent.current_hp_fraction <= 0.3:
        score += scoreConfig.STATUS_MOVE_OPPONENT_LOW_HP
    elif opponent.current_hp_fraction >= 0.75:
        score += scoreConfig.STATUS_MOVE_OPPONENT_HIGH_HP
    
    if _can_opponent_get_status(move.status, opponent):
        score += scoreConfig.STATUS_MOVE_OPPONENT_NO_STATUS
    else:
        score -= 100.0
    
    
    if opponent.status is not None:
        score -= 100.0
    else:
        score += scoreConfig.STATUS_MOVE_OPPONENT_NO_STATUS
    
    return score


def _can_opponent_get_status(status: Status, opponent: Pokemon) -> bool:
    opponent_types = {opponent.type_1, opponent.type_2}
    
    if status == Status.BRN and PokemonType.FIRE in opponent_types:
        return False
        
    if status == Status.PAR and PokemonType.ELECTRIC in opponent_types:
        return False
        
    if status in (Status.PSN, Status.TOX):
        if PokemonType.POISON in opponent_types or PokemonType.STEEL in opponent_types:
            return False
            
    if status == Status.FRZ and PokemonType.ICE in opponent_types:
        return False

    return True