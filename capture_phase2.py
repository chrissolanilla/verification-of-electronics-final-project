"""Retain course-harness logs/JUnit via the baseline adapter, isolating each coverage run."""
import os
from pathlib import Path
import sys
from craft_mutate import mutate
from baseline.capture_mutations import main

original = mutate.run_tb
index = 0


def isolated_run(*args):
    global index
    target = evidence / f'coverage_{index:02d}'
    target.mkdir()
    index += 1
    os.environ['GATE_RUN_DIR'] = str(target)
    return original(*args)


if __name__ == '__main__':
    evidence = Path(sys.argv[1]).resolve()
    evidence.mkdir(parents=True, exist_ok=True)
    mutate.run_tb = isolated_run
    main()
