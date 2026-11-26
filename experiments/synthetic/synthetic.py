"""Ten-scheme repeated insertion with a persistent SQLite index."""
import csv
import os
import random
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from benchmark_index import run_scheme
from labeling import SCHEMES

smoke = "JSON_LABELS_REPEATS" in os.environ
repeats, steps, width = (2, 4, 12) if smoke else (3, 80, 50)
document = {"items": [{"id": index, "value": [index, False]} for index in range(width)]}
rng = random.Random(2026)
writer = None
seen = set()
with TemporaryDirectory() as directory:
    database = Path(directory) / "index.sqlite"
    for repeat in range(repeats):
        schemes = list(SCHEMES)
        rng.shuffle(schemes)
        for scheme in schemes:
            for row in run_scheme(document, ("items",), "hotspot", steps, scheme, database, True):
                entry = {"workload": "hotspot", "repetition": repeat, **row}
                identity = repeat, scheme.name, row["step"]
                assert identity not in seen
                seen.add(identity)
                if scheme.name in ("dde", "ordpath", "dynamic-region", "qed", "stable-path"):
                    assert row["updated_existing"] == 0
                if writer is None:
                    writer = csv.DictWriter(sys.stdout, fieldnames=entry, lineterminator="\n")
                    writer.writeheader()
                writer.writerow(entry)
            database.unlink()
assert len(seen) == repeats * len(SCHEMES) * steps
