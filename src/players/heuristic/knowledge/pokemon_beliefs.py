from poke_env.battle import Move, MoveCategory, Pokemon, PokemonType

from config.translator import translate_pokemon_species
from players.heuristic.knowledge.threat_move import ThreatMove
from players.heuristic.utils.pokemon_role import PokemonRole


class PokemonBeliefs:
    def __init__(self, species: str):
        self.species: str | None = species
        self.role: PokemonRole | None = None
        self.item_probs: dict[str, float] = {}
        self.revealed_moves: dict[str, Move] = {}

    def update_facts(self, opponent_pokemon: Pokemon):
        """
        Update facts for the active opponent pokemon
        """
        item = opponent_pokemon.item

        if item is not None and item != "unknown_item":
            self.item_probs = {item: 1.0}

        for move in opponent_pokemon.moves.values():
            self.revealed_moves[move.id] = move

        if opponent_pokemon.last_move is not None:
            self.revealed_moves[opponent_pokemon.last_move.id] = (
                opponent_pokemon.last_move
            )

    def threat_distribution(
        self, opponent: Pokemon, coverage_probability: float = 0.3
    ) -> list[tuple[Move | ThreatMove, float]]:
        revealed_moves = list(self.revealed_moves.values())
        n_moves_unknown = max(0, 4 - len(revealed_moves))
        total = len(revealed_moves) + n_moves_unknown
        slot_weight = 1.0 / total

        # Get all moves and associate with the probability. If all moves are knowned, return it
        out: list[tuple[Move | ThreatMove, float]] = [
            (revealed_move, slot_weight) for revealed_move in revealed_moves
        ]
        if n_moves_unknown == 0:
            return out

        category = (
            MoveCategory.PHYSICAL
            if opponent.base_stats["atk"] >= opponent.base_stats["spa"]
            else MoveCategory.SPECIAL
        )
        stab_types = [opponent.type_1]
        if opponent.type_2 is not None:
            stab_types.append(opponent.type_2)

        coverage_types = [
            typ
            for typ in PokemonType
            if typ not in stab_types and typ != PokemonType.THREE_QUESTION_MARKS
        ]

        unknown_mass = n_moves_unknown * slot_weight
        for typ in stab_types:
            out.append(
                (
                    ThreatMove(f"stab_{typ.name.lower()}", typ, category),
                    unknown_mass * (1.0 - coverage_probability) / len(stab_types),
                )
            )

        for typ in coverage_types:
            out.append(
                (
                    ThreatMove(
                        f"coverage_{typ.name.lower()}", typ, category, base_power=80
                    ),
                    unknown_mass * coverage_probability / len(coverage_types),
                )
            )

        return out

    def is_item_confirmed(self):
        return 1.0 in self.item_probs.values()

    def __repr__(self):
        if self.species is None:
            return ""
        return f"OpponentTracker(species='{translate_pokemon_species(self.species)}', role={self.role}, item={self.item_probs})"
