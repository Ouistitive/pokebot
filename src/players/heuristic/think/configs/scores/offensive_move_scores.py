from players.heuristic.think.configs.scores.defaults import apply_section_defaults


class OffensiveMoveScores:
    def __init__(self):
        self.OFFENSIVE_MOVE_ACTIVE_IS_QUICKER = 0.0
        self.OFFENSIVE_MOVE_ACTIVE_IS_SLOWER = 0.0
        self.OFFENSIVE_MOVE_KILL_CONFIRM = 0.0
        self.OFFENSIVE_MOVE_KILL_CONFIRM_PRIORITY = 0.0
        self.OFFENSIVE_MOVE_OPPONENT_IS_DEFENSIVE_LOW_DAMAGE_RATIO = -0.0
        self.OFFENSIVE_MOVE_OPPONENT_IS_BULKY_LOW_DAMAGE_RATIO = -0.0
        self.OFFENSIVE_MOVE_OPPONENT_IS_OFFENSIVE_LOW_DAMAGE_RATIO = -0.0

    
    def apply_default_config(self):
        apply_section_defaults(self, "offensive_move")
