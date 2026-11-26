import os
"""Sweep initial nested array size and position using a frozen Flask export."""
import argparse
import csv
import random
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from benchmark_index import run_scheme
from labeling import SCHEMES, load_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--repeats", type=int, default=int(os.environ.get("JSON_LABELS_SWEEP_REPEATS", "7")))
    parser.add_argument("--steps", type=int, default=int(os.environ.get("JSON_LABELS_STEPS", "5")))
    args = parser.parse_args()
    if args.repeats < 1 or args.steps < 1:
        parser.error("repeats and steps must be positive")
    with args.input.open(encoding="utf-8") as file:
        source = load_json(file)
    target = next(i for i, issue in enumerate(source) if issue["number"] == 6187)
    exemplar, = source[target]["labels"]
    schemes = [s for s in SCHEMES if s.name in
               {"region", "dewey", "dde", "ordpath", "qed"}]
    positions = {"early": 0, "middle": len(source) // 2, "late": len(source) - 1}
    configs = [(size, location, scheme) for size in (1, 8, 32, 128)
               for location in positions for scheme in schemes]
    writer = None
    rng = random.Random(2026)
    with TemporaryDirectory() as directory:
        db = Path(directory) / "index.sqlite"
        for rep in range(args.repeats):
            rng.shuffle(configs)
            for size, location, scheme in configs:
                index = positions[location]
                document = list(source)
                document[target], document[index] = document[index], document[target]
                document[index] = {**document[index], "labels": [exemplar] * size}
                for result in run_scheme(document, (index, "labels"), "head",
                                         args.steps, scheme, db, True):
                    row = {"initial_width": size, "position": location,
                           "issue_index": index, "repetition": rep, **result}
                    if writer is None:
                        writer = csv.DictWriter(sys.stdout, fieldnames=row, lineterminator="\n")
                        writer.writeheader()
                    writer.writerow(row)
                db.unlink()


if __name__ == "__main__":
    main()
