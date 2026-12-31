from players.heuristic.think.configs.scores.defaults import apply_section_defaults


class SwitchScores:
    def __init__(self):
        self.SWITCH_DEFAULT_SCORE = 0.0
        self.SWITCH_COST = 0.0
        self.SWITCH_SWITCHED_CAN_TANK_EASILY = 0.0
        self.SWITCH_SWITCHED_CANNOT_TANK_EASILY = 0.0
        self.SWITCH_OPPONENT_LOW_HP = 0.0
        self.SWITCH_SWITCH_HAS_BETTER_MOVE = 0.0
        self.SWITCH_SWITCH_HAS_NOT_BETTER_MOVE = 0.0
        self.SWITCH_DECISION_MARGIN = 0.0

    def apply_default_config(self):
        apply_section_defaults(self, "switch")
