
from poke_env.battle import Battle, Move, Pokemon, SideCondition


entry_hazard = (SideCondition.STEALTH_ROCK, SideCondition.SPIKES, SideCondition.TOXIC_SPIKES, SideCondition.STICKY_WEB)

def is_entry_hazard(move: Move) -> bool:
    return move.side_condition in entry_hazard


def calculate_entry_hazard_score(move: Move, battle: Battle) -> float:
    if not is_entry_hazard(move):
        return 0.0
    
    score = 30.0
    opponent_side_conditions = battle.opponent_side_conditions
    
    if move.side_condition in (SideCondition.STEALTH_ROCK, SideCondition.STICKY_WEB):
        if move.side_condition in opponent_side_conditions:
            score -= 100.0
        else:
            score += 70.0

    elif move.side_condition == SideCondition.TOXIC_SPIKES:
        if move.side_condition in opponent_side_conditions:
            if opponent_side_conditions[move.side_condition] == 1:
                score += 30.0
            else:
                score -= 100.0
        else:
            score += 50.0
    
    elif move.side_condition == SideCondition.SPIKES:
        if move.side_condition in opponent_side_conditions:
            if opponent_side_conditions[move.side_condition] == 1:
                score += 30.0
            elif opponent_side_conditions[move.side_condition] == 2:
                score += 20.0
            else:
                score -= 100.0
        else:
            score += 60.0
    
    return score