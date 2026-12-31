import logging

from poke_env import Player
from poke_env.battle import AbstractBattle
from poke_env.player import BattleOrder, ForfeitBattleOrder

from players.heuristic.knowledge.knowledge import Knowledge
from players.heuristic.knowledge.perceiver import Perceiver
from players.heuristic.think.configs.scores_config import ScoresConfig
from players.heuristic.think.deliberator import Deliberator

logger = logging.getLogger(__name__)


class HeuristicPlayer(Player):
    def __init__(self, scores_config: ScoresConfig, *args, **kwargs):
        self.knowledge_by_battle: dict[str, Knowledge] = {}
        self.scores_config = scores_config

        self.perceiver = Perceiver()
        self.deliberator = Deliberator(self.scores_config)

        super().__init__(*args, **kwargs)

    def update_scores_config(self, scores_config: ScoresConfig):
        self.scores_config = scores_config
        self.deliberator = Deliberator(self.scores_config)

    def choose_move(self, battle: AbstractBattle) -> BattleOrder:
        safety_order = self._safety_order(battle)
        if safety_order is not None:
            return safety_order

        try:
            # At the beginning of the battle
            if battle.battle_tag not in self.knowledge_by_battle:
                self.knowledge_by_battle[battle.battle_tag] = Knowledge()

                team = [mon for mon in battle.team.values()]
                logger.debug("--- MY TEAM ---")
                for mon in team:
                    display = f"{mon.species} ["
                    for move in mon.moves:
                        display += " " + move

                    display += f" ] ({mon.item})"
                    logger.debug(display)

                logger.debug("--- ------- ---")

            knowledge = self.knowledge_by_battle.setdefault(
                battle.battle_tag, Knowledge()
            )
            self.perceiver.update(battle, knowledge)

            action = self.deliberator.deliberate(battle, knowledge)
            return self.create_order(action)

        except Exception:
            logger.exception(
                "choose_move crash | tag=%s turn=%s moves=%s switches=%s force_switch=%s",
                battle.battle_tag,
                battle.turn,
                battle.available_moves,
                battle.available_switches,
                battle.force_switch,
            )
            return self.choose_random_move(battle)

    def _battle_finished_callback(self, battle: AbstractBattle):
        try:
            knowledge = self.knowledge_by_battle.pop(battle.battle_tag, None)
            if knowledge is not None:
                logger.info(
                    "Battle %s beliefs: %s",
                    battle.battle_tag,
                    knowledge.pokemon_beliefs,
                )

        except Exception:
            logger.exception("finished_callback crash | tag=%s", battle.battle_tag)
        return super()._battle_finished_callback(battle)

    def _safety_order(self, battle: AbstractBattle):
        if battle.turn > 300:
            logger.warning(
                "Forfeit long battle %s turn=%s", battle.battle_tag, battle.turn
            )
            return ForfeitBattleOrder()

        if battle.turn > 150:
            if battle.turn % 25 == 0:
                logger.warning(
                    "Long battle %s turn=%s active=%s opp=%s",
                    battle.battle_tag,
                    battle.turn,
                    battle.active_pokemon,
                    battle.opponent_active_pokemon,
                )
            if battle.available_moves:
                best = max(battle.available_moves, key=lambda m: m.base_power)
                return self.create_order(best)

        return None
