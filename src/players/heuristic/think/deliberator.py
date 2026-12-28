import logging

from poke_env import Player
from poke_env.battle import AbstractBattle, Move, Pokemon, PokemonType, SideCondition

from config.translator import translate_pokemon_species
from players.damage import calculate_damage
from players.heuristic.knowledge.knowledge import Knowledge
from players.heuristic.knowledge.pokemon_beliefs import PokemonBeliefs
from players.heuristic.think.configs.scores.switch_scores import SwitchScores
from players.heuristic.think.configs.scores_config import ScoresConfig
from players.heuristic.think.scorers.damage_scorer import (
    calculate_offensive_move_score,
    calculate_self_switch_move_score,
    determine_pokemon_best_move_with_score,
)
from players.heuristic.think.scorers.hazard_scorer import (
    calculate_entry_hazard_score,
    is_entry_hazard,
)
from players.heuristic.think.scorers.status_scorer import (
    calculate_boost_move_score,
    calculate_heal_move_score,
    calculate_status_move_score,
)

logger = logging.getLogger(__name__)


class Deliberator:
    def __init__(self, scores_config: ScoresConfig):
        self.scores_config = scores_config

    def deliberate(self, battle: AbstractBattle, knowledge: Knowledge):
        action = self._do_default_action(battle)
        if action is not None:
            return action

        try:
            active_pokemon: Pokemon = battle.active_pokemon
            opponent_pokemon: Pokemon = battle.opponent_active_pokemon
            if active_pokemon is None or opponent_pokemon is None:
                return Player.choose_random_singles_move(battle)

            opponent_beliefs: PokemonBeliefs = knowledge.pokemon_beliefs[
                opponent_pokemon.species
            ]
            if opponent_beliefs is None:
                return Player.choose_random_singles_move(battle)

            moves = [move for move in battle.available_moves]
            available_switches: list[Pokemon] = battle.available_switches

            scored_actions = []

            for move in moves:
                score = self._evaluate_move(
                    battle,
                    knowledge,
                    move,
                    active_pokemon,
                    opponent_pokemon,
                    opponent_beliefs,
                    [mon for mon in battle.opponent_team.values()],
                )
                scored_actions.append((score, {"type": "move", "action": move}))

            for switch_option in available_switches:
                score = self._evaluate_switch(
                    battle,
                    active_pokemon,
                    switch_option,
                    opponent_pokemon,
                    opponent_beliefs,
                    self.scores_config.switch,
                )
                scored_actions.append(
                    (score, {"type": "switch", "action": switch_option})
                )

            if not scored_actions:
                return Player.choose_random_singles_move(battle)

            scored_actions.sort(key=lambda x: x[0], reverse=True)
            self._log_evaluated_moves(active_pokemon, opponent_pokemon, scored_actions)

            return scored_actions[0][1]["action"]

        except Exception as exc:
            logger.warning("Fallback to random move after deliberation error: %s", exc)
            return Player.choose_random_singles_move(battle)

    def _evaluate_move(
        self,
        battle: AbstractBattle,
        knowledge: Knowledge,
        move: Move,
        active: Pokemon,
        opponent: Pokemon,
        opponent_beliefs: PokemonBeliefs,
        opponent_team: list[Pokemon],
    ) -> float:
        score = 0.0

        if move.base_power == 0.0:
            if move.heal > 0:
                score = calculate_heal_move_score(
                    move, active, opponent, self.scores_config.heal_move
                )
            elif move.boosts:
                score = calculate_boost_move_score(
                    move,
                    active,
                    opponent_beliefs,
                    opponent_team,
                    self.scores_config.boost_move,
                )
            elif is_entry_hazard(move):
                score = calculate_entry_hazard_score(
                    move, battle, opponent_team, self.scores_config.hazard_move
                )
            else:
                score = calculate_status_move_score(
                    move, active, opponent, self.scores_config.status_move
                )

        else:
            # For moves like volt switch, flip turn, u turn...
            if move.self_switch:
                score = calculate_self_switch_move_score(
                    move,
                    active,
                    opponent,
                    opponent_beliefs,
                    self.scores_config.self_switch_move,
                )
            else:
                score = calculate_offensive_move_score(
                    move,
                    active,
                    opponent,
                    opponent_beliefs,
                    self.scores_config.offensive_move,
                )

        accuracy = move.accuracy if move.accuracy is not None else 1.0
        # Avoid punishing too severly when it has low accuracy
        if accuracy <= 0.9:
            accuracy = min(1.0, accuracy + 0.1)

        return score * accuracy * move.expected_hits

    def _evaluate_switch(
        self,
        battle: AbstractBattle,
        active_pokemon: Pokemon,
        pokemon_switch: Pokemon,
        opponent: Pokemon,
        opponent_beliefs: PokemonBeliefs,
        scoreConfig: SwitchScores,
    ) -> float:
        score = scoreConfig.SWITCH_DEFAULT_SCORE
        switching_cost = scoreConfig.SWITCH_COST

        expected_ratio = 0.0
        for move, prob in opponent_beliefs.threat_distribution(opponent):
            dmg = calculate_damage(
                move,
                opponent,
                pokemon_switch,
                attacker_stats_known=opponent.stats is not None,
                defender_stats_known=True,
            )
            expected_ratio += prob * (dmg / pokemon_switch.max_hp)

        # 2. Entry hazard chip on switch-in (Stealth Rock)
        rock_chip = 0.0
        if (
            SideCondition.STEALTH_ROCK in battle.side_conditions
            and pokemon_switch.item != "heavy_duty_boots"
        ):
            rock_chip = (1.0 / 8.0) * pokemon_switch.damage_multiplier(PokemonType.ROCK)
        total_risk = min(1.0, expected_ratio + rock_chip)

        if total_risk <= 0.2:
            score += scoreConfig.SWITCH_SWITCHED_CAN_TANK_EASILY
        else:
            score += scoreConfig.SWITCH_SWITCHED_CANNOT_TANK_EASILY

        if opponent.current_hp_fraction <= 0.2:
            score += scoreConfig.SWITCH_OPPONENT_LOW_HP

        best_active_move = determine_pokemon_best_move_with_score(
            active_pokemon, opponent
        )
        best_switch_move = determine_pokemon_best_move_with_score(
            pokemon_switch, opponent
        )

        if best_switch_move[1] > best_active_move[1] + switching_cost:
            score += scoreConfig.SWITCH_SWITCH_HAS_BETTER_MOVE
        else:
            score += scoreConfig.SWITCH_SWITCH_HAS_NOT_BETTER_MOVE

        if active_pokemon is not None and not active_pokemon.fainted:
            total_boosts = (
                sum(active_pokemon.boosts.values()) if active_pokemon.boosts else 0
            )
            if total_boosts > 0:
                score -= total_boosts * 15.0

        return score

    def _do_default_action(self, battle: AbstractBattle):
        if not battle.available_moves and not battle.available_switches:
            return Player.choose_random_singles_move(battle)
        if battle.opponent_active_pokemon is None:
            return Player.choose_random_singles_move(battle)

        return None

    def _log_evaluated_moves(
        self,
        active: Pokemon,
        opponent: Pokemon,
        scored_actions,
        is_log_needed: bool = False,
    ):
        if not is_log_needed:
            return

        logger.debug(
            "%s (%s) VS %s (%s)",
            translate_pokemon_species(active.species),
            active.current_hp_fraction,
            translate_pokemon_species(opponent.species),
            opponent.current_hp_fraction,
        )
        logger.debug("--- OPTIONS EVALUATED ---")
        for score, action_info in scored_actions:
            name = (
                action_info["action"].id
                if action_info["type"] == "move"
                else translate_pokemon_species(action_info["action"].species)
            )
            logger.debug(
                "[%s] %s -> Score : %s", action_info["type"].upper(), name, score
            )

