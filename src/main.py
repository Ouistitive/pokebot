
import argparse
import asyncio
import logging

from poke_env import SimpleHeuristicsPlayer

from config.logger import set_logging
from config.showdown_server import close_showdown_server, run_showdown_server
from players.heuristic.heuristic import HeuristicPlayer
from players.heuristic.think.configs.scores_config import ScoresConfig


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-v", "--verbose", action="store_true", help="show heuristic debug logs")
    args = parser.parse_args()
    set_logging(args)

    process = run_showdown_server()
    print(f"Pokemon Showdown server is running (PID: {process.pid})")
    
    score_config = ScoresConfig()
    score_config.set_default_config()
    
    a = HeuristicPlayer(score_config, battle_format="gen9randombattle", max_concurrent_battles=10)
    b = SimpleHeuristicsPlayer(battle_format="gen9randombattle", max_concurrent_battles=10)
    await a.battle_against(b, n_battles=1)
    print(f"Player `a` won {a.n_won_battles}/1")

    await a.ps_client.stop_listening()
    await b.ps_client.stop_listening()

    close_showdown_server(process)

if __name__ == "__main__":
    asyncio.run(main())