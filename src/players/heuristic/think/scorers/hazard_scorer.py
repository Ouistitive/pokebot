from poke_env.battle import Battle, Move, Pokemon, SideCondition

from players.heuristic.think.configs.scores.hazard_move_scores import HazardMoveScores

entry_hazard = (
    SideCondition.STEALTH_ROCK,
    SideCondition.SPIKES,
    SideCondition.TOXIC_SPIKES,
    SideCondition.STICKY_WEB,
)


def is_entry_hazard(move: Move) -> bool:
    return move.side_condition in entry_hazard


def calculate_entry_hazard_score(
    move: Move,
    battle: Battle,
    opponent_team: list[Pokemon],
    scoreConfig: HazardMoveScores,
) -> float:
    if not is_entry_hazard(move):
        return 0.0

    score = scoreConfig.HAZARD_MOVE_DEFAULT_SCORE
    opponent_side_conditions = battle.opponent_side_conditions

    for opponent in opponent_team:
        if opponent.fainted:
            continue

        score += scoreConfig.HAZARD_MOVE_PER_OPPONENT_ALIVE
        if opponent.current_hp_fraction > 0.4:
            score += scoreConfig.HAZARD_MOVE_PER_OPPONENT_LOW_HP

    if move.side_condition in (SideCondition.STEALTH_ROCK, SideCondition.STICKY_WEB):
        if move.side_condition in opponent_side_conditions:
            score -= 100.0
        else:
            score += scoreConfig.HAZARD_MOVE_ONE_LEVEL

    elif move.side_condition == SideCondition.TOXIC_SPIKES:
        if move.side_condition in opponent_side_conditions:
            if opponent_side_conditions[move.side_condition] == 1:
                score += scoreConfig.HAZARD_MOVE_TOXIK_SPIKE_1
            else:
                score -= 100.0
        else:
            score += scoreConfig.HAZARD_MOVE_TOXIK_SPIKE_0

    elif move.side_condition == SideCondition.SPIKES:
        if move.side_condition in opponent_side_conditions:
            if opponent_side_conditions[move.side_condition] == 1:
                score += scoreConfig.HAZARD_MOVE_SPIKE_1
            elif opponent_side_conditions[move.side_condition] == 2:
                score += scoreConfig.HAZARD_MOVE_SPIKE_2
            else:
                score -= 100.0
        else:
            score += scoreConfig.HAZARD_MOVE_SPIKE_0

    return score

