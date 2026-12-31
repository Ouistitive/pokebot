import json
import random
from pathlib import Path

from players.heuristic.think.configs.scores.boost_move_scores import BoostMoveScores
from players.heuristic.think.configs.scores.defaults import load_default_scores
from players.heuristic.think.configs.scores.hazard_move_scores import HazardMoveScores
from players.heuristic.think.configs.scores.heal_move_scores import HealMoveScores
from players.heuristic.think.configs.scores.offensive_move_scores import (
    OffensiveMoveScores,
)
from players.heuristic.think.configs.scores.self_switch_move_scores import (
    SelfSwitchMoveScores,
)
from players.heuristic.think.configs.scores.status_move_scores import StatusMoveScores
from players.heuristic.think.configs.scores.switch_scores import SwitchScores


class ScoresConfig:
    def __init__(self):
        self.boost_move = BoostMoveScores()
        self.hazard_move = HazardMoveScores()
        self.heal_move = HealMoveScores()
        self.offensive_move = OffensiveMoveScores()
        self.self_switch_move = SelfSwitchMoveScores()
        self.status_move = StatusMoveScores()
        self.switch = SwitchScores()

    def apply_default_config(self):
        self.boost_move.apply_default_config()
        self.hazard_move.apply_default_config()
        self.heal_move.apply_default_config()
        self.offensive_move.apply_default_config()
        self.self_switch_move.apply_default_config()
        self.status_move.apply_default_config()
        self.switch.apply_default_config()

    def load_default_config(
        self,
        config_path: str | Path | None = None,
        data: dict[str, dict[str, float]] | None = None,
    ):
        load_default_scores(config_path, data)
        return self

    def _sections(self):
        return [
            self.boost_move,
            self.hazard_move,
            self.heal_move,
            self.offensive_move,
            self.self_switch_move,
            self.status_move,
            self.switch,
        ]

    def mutate_scores(
        self,
        delta: float = 15.0,
        min_val: float = -150.0,
        max_val: float = 150.0,
        uniform: bool = False,
    ):
        for section in self._sections():
            for attr, val in vars(section).items():
                if uniform:
                    new_val = random.uniform(min_val, max_val)
                else:
                    new_val = val + random.uniform(-delta, delta)
                    new_val = max(min_val, min(max_val, new_val))
                setattr(section, attr, round(new_val, 2))

    def flatten_config(self) -> list[tuple[str, str, float]]:
        genes = []
        sections = [
            ("boost_move", self.boost_move),
            ("hazard_move", self.hazard_move),
            ("heal_move", self.heal_move),
            ("offensive_move", self.offensive_move),
            ("self_switch_move", self.self_switch_move),
            ("status_move", self.status_move),
            ("switch", self.switch),
        ]

        for sec_name, sec_obj in sections:
            for attr, val in sorted(vars(sec_obj).items()):
                genes.append((sec_name, attr, float(val)))

        return genes


def default_scores_config() -> ScoresConfig:
    """Build a scores config from the default values."""
    config = ScoresConfig()
    config.load_default_config()
    config.apply_default_config()
    return config


def read_scores_config_file():
    config_path = Path(__file__).with_name("scores_config.json")
    with config_path.open(encoding="utf-8") as f:
        data = json.load(f)

    load_default_scores(data=data)

    genes = [
        (section, name, float(value))
        for section, scores in data.items()
        for name, value in scores.items()
    ]

    return rebuild_config(genes)


def rebuild_config(genes: list[tuple[str, str, float]]) -> ScoresConfig:
    cfg = ScoresConfig()
    for sec_name, attr, val in genes:
        setattr(getattr(cfg, sec_name), attr, round(val, 2))

    return cfg

