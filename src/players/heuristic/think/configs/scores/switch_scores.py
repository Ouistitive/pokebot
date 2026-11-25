
class SwitchScores:
    def __init__(self):
        self.SWITCH_DEFAULT_SCORE = 0.0
        self.SWITCH_COST = 0.0
        
        self.SWITCH_OPPONENT_LOW_HP = 0.0
        
    
    def set_default_config(self):
        self.SWITCH_DEFAULT_SCORE = 40.0
        self.SWITCH_COST = 20.0
        
        self.SWITCH_OPPONENT_LOW_HP = -30.0