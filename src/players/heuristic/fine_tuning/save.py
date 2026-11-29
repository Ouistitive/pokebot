
from datetime import datetime, timezone
import json
import os
from pathlib import Path

from players.heuristic.fine_tuning.genome import Genome


def genome_to_dict(genome: Genome) -> dict[str, dict[str, float]]:
    result: dict[str, dict[str, float]] = {}
    for section, attr, value in genome:
        result.setdefault(section, {})[attr] = value
    return result


def save_generation_history(
    output_dir: Path,
    generation: int,
    ranked_winrate: list[float],
    ranked_genomes: list[Genome],
    best_winrate_history: list[float],
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    best_genome = ranked_genomes[0]
    best_winrate = ranked_winrate[0]

    summary_entry = {
        "generation": generation,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "best_winrate": best_winrate,
        "best_winrate_history": best_winrate_history,
        "ranked_winrate": ranked_winrate,
        "best_genome_dict": genome_to_dict(best_genome),
    }

    history_path = output_dir / "history.jsonl"
    with history_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(summary_entry) + "\n")

    checkpoint_payload = {
        **summary_entry,
        "ranked_genomes": ranked_genomes,
    }

    checkpoint_path = output_dir / "latest_checkpoint.json"
    tmp_path = output_dir / "latest_checkpoint.json.tmp"
    with tmp_path.open("w", encoding="utf-8") as f:
        json.dump(checkpoint_payload, f, indent=2)

    os.replace(tmp_path, checkpoint_path)