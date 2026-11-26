import os
"""Benchmark nested arrays of NYC 311 records at fixed document size."""
import argparse
import csv
import random
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from benchmark_index import run_scheme
from labeling import JsonTree, SCHEMES, load_json, preorder

WIDTHS = (1, 4, 8, 16, 32, 128)
POSITIONS = ("early", "middle", "late")
NAMES = ("region", "dewey", "dde", "ordpath", "qed")


def partition(records, width, position):
    remaining = len(records) - width
    start = {"early": 0, "middle": remaining // 2, "late": remaining}[position]
    return {"a_before": records[:start], "b_target": records[start:start + width],
            "c_after": records[start + width:]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    with args.input.open(encoding="utf-8-sig") as file:
        records = load_json(file)
    if not isinstance(records, list) or len(records) != 200:
        parser.error("Expected the frozen export of 200 records")
    schemes = {scheme.name: scheme for scheme in SCHEMES}
    configs = [(width, pos, name) for width in WIDTHS for pos in POSITIONS for name in NAMES]
    rng = random.Random(2026)
    writer = None
    with TemporaryDirectory() as directory:
        db = Path(directory) / "index.sqlite"
        for repeat in range(int(os.environ.get("JSON_LABELS_SWEEP_REPEATS", "5"))):
            rng.shuffle(configs)
            for width, pos, name in configs:
                document = partition(records, width, pos)
                target_nodes = sum(1 for _ in preorder(JsonTree(document["b_target"]).root)) - 1
                for result in run_scheme(document, ("b_target",), "head", int(os.environ.get("JSON_LABELS_STEPS", "3")),
                                         schemes[name], db, True):
                    row = {"width": width, "position": pos, "target_nodes": target_nodes,
                           "repetition": repeat, **result}
                    if writer is None:
                        writer = csv.DictWriter(sys.stdout, fieldnames=row, lineterminator="\n")
                        writer.writeheader()
                    writer.writerow(row)
                db.unlink()


if __name__ == "__main__":
    main()
