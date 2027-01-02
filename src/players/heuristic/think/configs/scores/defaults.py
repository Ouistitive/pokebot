import json
from pathlib import Path

DEFAULT_SCORES: dict[str, dict[str, float]] = {}

_DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent / "scores_config.json"


def load_default_scores(
    path: str | Path | None = None,
    data: dict[str, dict[str, float]] | None = None,
) -> dict[str, dict[str, float]]:
    """Load the default scores from a JSON file into the global DEFAULT_SCORES mapping."""
    if data is None:
        config_path = Path(path) if path is not None else _DEFAULT_CONFIG_PATH
        with config_path.open(encoding="utf-8") as f:
            data = json.load(f)

    DEFAULT_SCORES.clear()
    for section, scores in data.items():
        DEFAULT_SCORES[section] = {name: float(value) for name, value in scores.items()}

    return DEFAULT_SCORES


def apply_section_defaults(section: object, section_name: str) -> None:
    """Copy the global default scores for a section onto that section instance."""
    defaults = DEFAULT_SCORES[section_name]
    current = set(vars(section))
    expected = set(defaults)

    unknown = expected - current
    missing = current - expected
    if unknown:
        raise AttributeError(
            f"Unknown default score(s) for '{section_name}': {sorted(unknown)}"
        )
    if missing:
        raise KeyError(
            f"Missing default score(s) for '{section_name}': {sorted(missing)}"
        )

    for name, value in defaults.items():
        setattr(section, name, value)


load_default_scores()
