from math import sqrt

from scipy.stats import chi2, t


def calculate_unbiased_sample_variance(winrates: list[float]) -> float:
    n = len(winrates)

    total_sum = 0
    mean_winrates = sum(winrates) / n
    for winrate in winrates:
        total_sum += (winrate - mean_winrates) ** 2

    return (1 / (n - 1)) * total_sum


def calculate_variance_confidence_intervals(
    winrates: list[float], alpha: float = 0.05
) -> tuple[float, float]:
    n = len(winrates)
    degree_of_freedom = n - 1
    unbiased_sample_variance = calculate_unbiased_sample_variance(winrates)

    return (
        round(
            float(
                (degree_of_freedom * unbiased_sample_variance)
                / chi2.ppf(1 - alpha / 2, df=degree_of_freedom)
            ),
            3,
        ),
        round(
            float(
                (degree_of_freedom * unbiased_sample_variance)
                / chi2.ppf(alpha / 2, df=degree_of_freedom)
            ),
            3,
        ),
    )


def calculate_unbiased_sample_mean(winrates: list[float]) -> float:
    total = sum(winrates)
    return total / len(winrates)


def calculate_mean_confidence_intervals(
    winrates: list[float], alpha: float = 0.05
) -> tuple[float, float]:
    n = len(winrates)
    degree_of_freedom = n - 1
    mean_winrates = sum(winrates) / n
    student_crit = float(t.ppf(1 - alpha / 2, df=degree_of_freedom))
    variance = calculate_unbiased_sample_variance(winrates)

    return (
        round(mean_winrates - student_crit * (sqrt(variance) / sqrt(n)), 3),
        round(mean_winrates + student_crit * (sqrt(variance) / sqrt(n)), 3),
    )
