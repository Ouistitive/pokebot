from players.heuristic.think.configs.scores.defaults import apply_section_defaults


class StatusMoveScores:
    def __init__(self):
        self.STATUS_MOVE_DEFAULT_SCORE = 0.0
        self.STATUS_MOVE_OPPONENT_LOW_HP = -0.0
        self.STATUS_MOVE_OPPONENT_HIGH_HP = 0.0
        self.STATUS_MOVE_OPPONENT_NO_STATUS = 0.0


    def apply_default_config(self):
        apply_section_defaults(self, "status_move")
