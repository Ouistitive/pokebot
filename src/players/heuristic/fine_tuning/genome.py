
import copy
import random

from players.heuristic.think.configs.scores_config import ScoresConfig, rebuild_config

Genome = list[tuple[str, str, float]]


def generate_base_genomes() -> list[Genome]:
    base_config = ScoresConfig()
    base_config.set_default_config()
    genomes = [base_config.flatten_config()]

    for _ in range(8):
        cfg = copy.deepcopy(base_config)
        cfg.mutate_scores(delta=50.0)
        genomes.append(cfg.flatten_config())

    for _ in range(2):
        cfg = ScoresConfig()
        cfg.mutate_scores(min_val=-100.0, max_val=100.0, uniform=True)
        genomes.append(cfg.flatten_config())

    return genomes


def generate_next_generation(previous_generation: list[Genome]) -> list[Genome]:
    base_config = ScoresConfig()
    base_config.set_default_config()
    genomes = [base_config.flatten_config()]

    for _ in range(4):
        mutated = previous_generation[random.randint(0, len(previous_generation) - 1)]
        config = rebuild_config(mutated)
        config.mutate_scores(delta=20.0)
        genomes.append(config.flatten_config())

    for _ in range(4):
        parent_1, parent_2 = random.sample(previous_generation, 2)
        config_1 = rebuild_config(parent_1)
        config_2 = rebuild_config(parent_2)
        config = average_configs(config_1, config_2)
        genomes.append(config.flatten_config())

    for _ in range(2):
        cfg = ScoresConfig()
        cfg.mutate_scores(min_val=-100.0, max_val=100.0, uniform=True)
        genomes.append(cfg.flatten_config())

    return genomes


def average_configs(cfg_a: ScoresConfig, cfg_b: ScoresConfig) -> ScoresConfig:
    child = ScoresConfig()

    for sec_a, sec_b, sec_child in zip(cfg_a._sections(), cfg_b._sections(), child._sections()):
        for attr, val_a in vars(sec_a).items():
            val_b = getattr(sec_b, attr)
            setattr(sec_child, attr, round((val_a + val_b) / 2, 2))

    return child