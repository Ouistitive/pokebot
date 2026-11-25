
from players.heuristic.think.configs.scores.boost_move_scores import BoostMoveScores
from players.heuristic.think.configs.scores.hazard_move_scores import HazardMoveScores
from players.heuristic.think.configs.scores.heal_move_scores import HealMoveScores
from players.heuristic.think.configs.scores.offensive_move_scores import OffensiveMoveScores
from players.heuristic.think.configs.scores.self_switch_moves_scores import SelfSwitchMovesScores
from players.heuristic.think.configs.scores.status_move_scores import StatusMoveScores
from players.heuristic.think.configs.scores.switch_scores import SwitchScores


class ScoresConfig:
    def __init__(self):
        self.boost_move = BoostMoveScores()
        self.hazard_move = HazardMoveScores()
        self.heal_move = HealMoveScores()
        self.offensive_move = OffensiveMoveScores()
        self.self_switch_move = SelfSwitchMovesScores()
        self.status_move = StatusMoveScores()
        self.switch = SwitchScores()
        
    
    def set_default_config(self):
        self.boost_move.set_default_config()
        self.hazard_move.set_default_config()
        self.heal_move.set_default_config()
        self.offensive_move.set_default_config()
        self.self_switch_move.set_default_config()
        self.status_move.set_default_config()
        self.switch.set_default_config()