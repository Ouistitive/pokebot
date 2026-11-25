
class StatusMoveScores:
    def __init__(self):
        self.STATUS_MOVE_DEFAULT_SCORE = 0.0
        self.STATUS_MOVE_OPPONENT_LOW_HP = -0.0
        self.STATUS_MOVE_OPPONENT_HIGH_HP = 0.0
        self.STATUS_MOVE_OPPONENT_NO_STATUS = 0.0


    def set_default_config(self):
        self.STATUS_MOVE_DEFAULT_SCORE = 40.0
        self.STATUS_MOVE_OPPONENT_LOW_HP = -20.0
        self.STATUS_MOVE_OPPONENT_HIGH_HP = 50.0
        self.STATUS_MOVE_OPPONENT_NO_STATUS = 20.0