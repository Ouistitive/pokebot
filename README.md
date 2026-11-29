# PokéBot

PokéBot is a set of agents and tools to learn them how to play at Pokémon on a Pokemon Showdown Server.

## Architecture

## How to run

To run this repo, please paste the following commands:
```bash
uv sync
uv run src/main.py [play, benchmark, finetune]
```

### Modes

Several modes exist to run the HeuristicPlayer:
1. Play: Run the HeuristicPlayer against the SimpleHeuristicsPlayer (from PokeEnv) to test its capabilities. The `-v` parameter allows to write in a `out.txt` the output of the battle (best moves score, what the pokémon does...)
2. Benchmark: Run the HeuristicPlayer against a set of player to calculate its winrate. It writes in a `results/benchmark.csv`
3. Finetune: 