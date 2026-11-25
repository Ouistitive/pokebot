
class SelfSwitchMovesScores:
    def __init__(self):
        self.SELF_SWITCH_DEFAULT_SCORE = 0.0
        self.SELF_SWITCH_OPPONENT_LOW_HP = -0.0
        self.SELF_SWITCH_OPPONENT_HIGH_HP = 0.0


    def set_default_config(self):
        self.SELF_SWITCH_DEFAULT_SCORE = 70.0
        self.SELF_SWITCH_OPPONENT_LOW_HP = -10.0
        self.SELF_SWITCH_OPPONENT_HIGH_HP = 10.0