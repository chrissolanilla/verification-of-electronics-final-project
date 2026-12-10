"""Run the unchanged course scorer, retaining the evidence it normally discards."""
import json
from pathlib import Path
import sys
import time

from craft_mutate import mutate


def main():
    evidence = Path(sys.argv[1]).resolve()
    evidence.mkdir(parents=True, exist_ok=True)
    sys.argv = [sys.argv[0]] + sys.argv[2:]
    original_run = mutate.run_tb
    original_parse = mutate.parse_junit
    runs = []

    def parse(path):
        (evidence / f"run_{len(runs):02d}.junit.xml").write_bytes(Path(path).read_bytes())
        return original_parse(path)

    def run(*args):
        start = time.monotonic()
        result = original_run(*args)
        wall = time.monotonic() - start
        (evidence / f"run_{len(runs):02d}.log").write_text(result["out"])
        runs.append({k: v for k, v in result.items() if k != "out"} | {"wall_seconds": wall})
        (evidence / "runs.json").write_text(json.dumps(runs, indent=2) + "\n")
        return result

    mutate.parse_junit = parse
    mutate.run_tb = run
    mutate.main()


if __name__ == "__main__":
    main()
