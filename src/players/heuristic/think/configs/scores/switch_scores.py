
class SwitchScores:
    def __init__(self):
        self.SWITCH_DEFAULT_SCORE = 0.0
        self.SWITCH_COST = 0.0
        self.SWITCH_SWITCHED_CAN_TANK_EASILY = 0.0
        self.SWITCH_SWITCHED_CANNOT_TANK_EASILY = 0.0
        self.SWITCH_OPPONENT_LOW_HP = 0.0
        self.SWITCH_SWITCH_HAS_BETTER_MOVE = 0.0
        self.SWITCH_SWITCH_HAS_NOT_BETTER_MOVE = 0.0
        
    
    def set_default_config(self):
        self.SWITCH_DEFAULT_SCORE = 40.0
        self.SWITCH_COST = 20.0
        self.SWITCH_SWITCHED_CAN_TANK_EASILY = 15.0
        self.SWITCH_SWITCHED_CANNOT_TANK_EASILY = -15.0
        self.SWITCH_OPPONENT_LOW_HP = -30.0
        self.SWITCH_SWITCH_HAS_BETTER_MOVE = 40.0
        self.SWITCH_SWITCH_HAS_NOT_BETTER_MOVE = -60.0