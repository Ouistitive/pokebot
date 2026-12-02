from players.heuristic.think.configs.scores.defaults import apply_section_defaults


class HazardMoveScores:
    def __init__(self):
        self.HAZARD_MOVE_DEFAULT_SCORE = 0.0
        self.HAZARD_MOVE_PER_OPPONENT_ALIVE = 0.0
        self.HAZARD_MOVE_PER_OPPONENT_LOW_HP = 0.0
        self.HAZARD_MOVE_ONE_LEVEL = 0.0
        self.HAZARD_MOVE_TOXIK_SPIKE_0 = 0.0
        self.HAZARD_MOVE_TOXIK_SPIKE_1 = 0.0
        self.HAZARD_MOVE_SPIKE_0 = 0.0
        self.HAZARD_MOVE_SPIKE_1 = 0.0
        self.HAZARD_MOVE_SPIKE_2 = 0.0
    
    def apply_default_config(self):
        apply_section_defaults(self, "hazard_move")
