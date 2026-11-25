

class HazardMoveScores:
    def __init__(self):
        self.HAZARD_MOVE_DEFAULT_SCORE = 0.0
        self.HAZARD_MOVE_ONE_LEVEL = 0.0
        self.HAZARD_MOVE_TOXIK_SPIKE_0 = 0.0
        self.HAZARD_MOVE_TOXIK_SPIKE_1 = 0.0
        self.HAZARD_MOVE_SPIKE_0 = 0.0
        self.HAZARD_MOVE_SPIKE_1 = 0.0
        self.HAZARD_MOVE_SPIKE_2 = 0.0
    
    def set_default_config(self):        
        self.HAZARD_MOVE_DEFAULT_SCORE = 30.0
        self.HAZARD_MOVE_ONE_LEVEL = 70.0
        self.HAZARD_MOVE_TOXIK_SPIKE_0 = 50.0
        self.HAZARD_MOVE_TOXIK_SPIKE_1 = 30.0
        self.HAZARD_MOVE_SPIKE_0 = 60.0
        self.HAZARD_MOVE_SPIKE_1 = 30.0
        self.HAZARD_MOVE_SPIKE_2 = 20.0