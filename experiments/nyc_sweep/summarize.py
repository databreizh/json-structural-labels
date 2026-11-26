import os
import csv
import sys
from collections import defaultdict
from itertools import product
from statistics import median

from sweep import WIDTHS, POSITIONS, NAMES

groups = defaultdict(list)
seen = set()
with open(sys.argv[1], newline="", encoding="utf-8") as file:
    for row in csv.DictReader(file):
        group = int(row["width"]), row["position"], row["scheme"]
        repeat, step = int(row["repetition"]), int(row["step"])
        key = (*group, repeat, step)
        assert key not in seen
        seen.add(key)
        groups[group].append(row)
        assert int(row["nodes_before"]) == 6503 + 2 * step
        assert row["inserted"] == "2" and row["deleted"] == "0"
        assert int(row["total_ns"]) == sum(int(row[k]) for k in ("edit_ns", "label_ns", "index_ns"))
        if row["scheme"] == "dewey":
            assert int(row["updated_existing"]) == int(row["target_nodes"]) + 2 * step
        if row["scheme"] in ("dde", "ordpath", "qed"):
            assert row["updated_existing"] == "0"

assert seen == set(product(WIDTHS, POSITIONS, NAMES, range(int(os.environ.get("JSON_LABELS_SWEEP_REPEATS", "5"))), range(int(os.environ.get("JSON_LABELS_STEPS", "3")))))
writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(("width", "position", "scheme", "n", "initial_target_nodes",
                 "median_updated_existing", "median_label_ms", "median_index_ms", "median_total_ms"))
for group, data in sorted(groups.items()):
    writer.writerow((*group, len(data), data[0]["target_nodes"],
                     median(int(r["updated_existing"]) for r in data),
                     *(round(median(int(r[k]) for r in data) / 1e6, 4)
                       for k in ("label_ns", "index_ns", "total_ns"))))
