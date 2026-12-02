from players.heuristic.think.configs.scores.defaults import apply_section_defaults


class SelfSwitchMoveScores:
    def __init__(self):
        self.SELF_SWITCH_DEFAULT_SCORE = 0.0
        self.SELF_SWITCH_OPPONENT_LOW_HP = -0.0
        self.SELF_SWITCH_OPPONENT_HIGH_HP = 0.0
        self.SELF_SWITCH_BEST_MOVE_SCORE_LOW = 0.0
        self.SELF_SWITCH_OPPONENT_IS_DEFENSIVE = 0.0


    def apply_default_config(self):
        apply_section_defaults(self, "self_switch_move")
