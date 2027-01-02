import argparse
import asyncio

from commands.run_benchmark import run_benchmark
from commands.run_finetune import run_finetune
from commands.run_play import run_play
from commands.run_stats import run_stats
from config.logger import set_logging
from config.showdown_server import close_showdown_server, run_showdown_server


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "mode",
        choices=["benchmark", "play", "finetune", "stats"],
        help="Mode d'exécution à lancer",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true", help="show heuristic debug logs"
    )

    args = parser.parse_args()
    set_logging(args)

    process = run_showdown_server()
    print(f"Pokemon Showdown server is running (PID: {process.pid})")

    try:
        if args.mode == "play":
            await run_play()
        elif args.mode == "benchmark":
            await run_benchmark()
        elif args.mode == "finetune":
            await run_finetune()
        elif args.mode == "stats":
            run_stats()
        else:
            print("Mode not exists")

    finally:
        close_showdown_server(process)


if __name__ == "__main__":
    asyncio.run(main())
