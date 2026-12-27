from dataclasses import dataclass

from poke_env.battle import MoveCategory, PokemonType


@dataclass(frozen=True)
class ThreatMove:
    id: str
    type: PokemonType
    category: MoveCategory
    base_power: int = 80
    accuracy: float = 1.0
    priority: int = 0
    expected_hits: float = 1.0
