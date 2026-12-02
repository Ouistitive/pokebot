from players.heuristic.think.configs.scores.defaults import apply_section_defaults


class BoostMoveScores:
    def __init__(self):
        self.BOOST_MOVE_DEFAULT_SCORE = 0.0
        self.BOOST_MOVE_ACTIVE_HAS_LOW_HP = 0.0
        self.BOOST_MOVE_OFFENSIVE_OPPONENT_IS_DEFENSIVE = 0.0
        self.BOOST_MOVE_OFFENSIVE_OPPONENT_TEAM_HAS_LOW_HP = 0.0
        self.BOOST_MOVE_OFFENSIVE_OPPONENT_TEAM_HAS_HIGH_HP = 0.0
        self.BOOST_MOVE_DEFENSIVE_ACTIVE_HAS_HIGH_HP = 0.0
        self.BOOST_MOVE_DEFENSIVE_ACTIVE_HAS_LOW_HP = 0.0


    def apply_default_config(self):
        apply_section_defaults(self, "boost_move")
