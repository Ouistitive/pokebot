from players.heuristic.think.configs.scores.defaults import apply_section_defaults


class HealMoveScores:
    def __init__(self):
        self.HEAL_MOVE_DEFAULT_SCORE = 0.0
        self.HEAL_MOVE_ACTIVE_HAS_BELOW_HALF_HP = 0.0
        self.HEAL_MOVE_ACTIVE_HAS_ABOVE_HALF_HP = -0.0
        self.HEAL_MOVE_ACTIVE_IS_QUICKER = 0.0


    def apply_default_config(self):
        apply_section_defaults(self, "heal_move")
