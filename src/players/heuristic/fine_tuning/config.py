from dataclasses import dataclass


@dataclass(frozen=True)
class GeneticAlgorithmConfig:
    max_generations: int = 100
    total_genomes: int = 100
    base_delta: float = 50.0
    base_immigrant_ratio: float = 0.20

    mutation_delta: float = 20.0
    crossover_mutation_delta: float = 10.0
    elite_ratio: float = 0.15
    mutation_elite_ratio: float = 0.35
    mutation_other_ratio: float = 0.15
    crossover_ratio: float = 0.25
    immigrant_ratio: float = 0.10

    n_battle: int = 500
    max_concurrent_battle: int = 10

    @classmethod
    def population_counts(cls) -> dict[str, int]:
        items = [
            ("elite", cls.elite_ratio),
            ("mutation_elite", cls.mutation_elite_ratio),
            ("mutation_other", cls.mutation_other_ratio),
            ("crossover", cls.crossover_ratio),
            ("immigrant", cls.immigrant_ratio),
        ]

        raw = {name: cls.total_genomes * ratio for name, ratio in items}
        counts = {name: int(value) for name, value in raw.items()}
        remaining = cls.total_genomes - sum(counts.values())

        for name in sorted(raw, key=lambda n: raw[n] - counts[n], reverse=True)[
            :remaining
        ]:
            counts[name] += 1

        return counts

    @classmethod
    def base_immigrant_count(cls) -> int:
        return max(
            0,
            min(
                cls.total_genomes - 1,
                round(cls.total_genomes * cls.base_immigrant_ratio),
            ),
        )

