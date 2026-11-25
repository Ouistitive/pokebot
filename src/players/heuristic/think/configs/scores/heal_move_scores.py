
class HealMoveScores:
    def __init__(self):
        self.HEAL_MOVE_DEFAULT_SCORE = 0.0
        self.HEAL_MOVE_ACTIVE_HAS_BELOW_HALF_HP = 0.0
        self.HEAL_MOVE_ACTIVE_HAS_ABOVE_HALF_HP = -0.0
        self.HEAL_MOVE_ACTIVE_IS_QUICKER = 0.0
        

    def set_default_config(self):
        self.HEAL_MOVE_DEFAULT_SCORE = 50.0
        self.HEAL_MOVE_ACTIVE_HAS_BELOW_HALF_HP = 70.0
        self.HEAL_MOVE_ACTIVE_HAS_ABOVE_HALF_HP = -30.0
        self.HEAL_MOVE_ACTIVE_IS_QUICKER = 20.0