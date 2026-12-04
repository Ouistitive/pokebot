
from pathlib import Path
import re

import numpy as np


def resume_generations(generations: list[list[float]]):
  for idx, gen in enumerate(generations, start=1):
    arr = np.asarray(gen, dtype=float)
    q25, med, q75, p90 = np.percentile(arr, [25, 50, 75, 90])
    bas_10 = np.mean(arr < 10.0) * 100
    print(
        f"Generation {idx:02d} | min={arr.min():5.1f}% | Q25={q25:5.1f}% | "
        f"med={med:5.1f}% | Q75={q75:5.1f}% | P90={p90:5.1f}% | "
        f"max={arr.max():5.1f}% | <10%={bas_10:4.1f}%"
    )


def read_against_shplayer(file_path: Path) -> list[list[float]]:
    generations: list[list[float]] = []
    
    with open(file_path) as file:
        content = file.read()
        blocks = re.split(r"\s*--\s*GENERATION\s+\d+\s*--\s*\n?", content)
        i = 0
        
        for block in blocks:
            generations.append([])
            block = block.split("\n")
            
            for line in block:
                match = re.search(r"\((\d+(?:\.\d+)?)%\)", line)
                percentage = float(match.group(1)) if match else None
                
                if percentage is not None:
                    generations[i].append(percentage)
            
            i += 1
    
    # Remove first list (it is empty) and remove last one (not complete)
    return generations[1:-2]


def stats_against_simple_heuristics_player(file_path: Path):
    generations = read_against_shplayer(file_path)
    sorted_gens = [sorted(gen, reverse=True) for gen in generations]

    resume_generations(sorted_gens)