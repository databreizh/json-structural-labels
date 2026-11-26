import os
"""Validate the sweep and summarize each condition."""
import csv
import itertools
import sys
from collections import defaultdict
from statistics import median

with open(sys.argv[1], newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))
groups = defaultdict(list)
keys = set()
for row in rows:
    group = int(row["initial_width"]), row["position"], row["scheme"]
    key = (*group, int(row["repetition"]), int(row["step"]))
    assert key not in keys
    keys.add(key)
    groups[group].append(row)
    assert row["inserted"] == "2" and row["deleted"] == "0"
    assert int(row["total_ns"]) == sum(int(row[k]) for k in ("edit_ns", "label_ns", "index_ns"))
    if row["scheme"] in ("dde", "ordpath", "qed"):
        assert row["updated_existing"] == "0"
    if row["scheme"] == "dewey":
        assert int(row["updated_existing"]) == 10 * group[0] + 2 * key[-1]
assert keys == set(itertools.product((1, 8, 32, 128), ("early", "middle", "late"),
                                     ("region", "dewey", "dde", "ordpath", "qed"),
                                     range(int(os.environ.get("JSON_LABELS_SWEEP_REPEATS", "7"))), range(int(os.environ.get("JSON_LABELS_STEPS", "5")))))
writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(("initial_width", "position", "scheme", "n", "median_updated_existing",
                 "median_label_ms", "median_index_ms", "median_total_ms"))
for group, data in sorted(groups.items()):
    writer.writerow((*group, len(data), median(int(r["updated_existing"]) for r in data),
                     *(round(median(int(r[k]) for r in data) / 1e6, 4)
                       for k in ("label_ns", "index_ns", "total_ns"))))
