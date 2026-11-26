"""Compare deterministic counters with the frozen full-protocol measurements."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from reproduce import ROOT

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("run", type=Path)
args = parser.parse_args()
run = args.run.resolve()
report = json.loads((run / "report.json").read_text(encoding="utf-8"))
if report["profile"] != "full" or report["status"] != "validated":
    parser.error("Choose a successfully validated full run")
for job in report["jobs"]:
    if job == "profile":
        print("profile: phase timings validated by the runner; no deterministic counters")
        continue
    expected = ROOT / "reference" / job
    if job == "global":
        expected = expected / "linux"

    def records(path):
        with path.open(newline="", encoding="utf-8-sig") as source:
            rows = list(csv.DictReader(source))
        return rows

    actual = records(run / job / "measurements.csv")
    reference = records(expected / "measurements.csv")
    fields = sorted(set(actual[0]) & set(reference[0]) -
                    {key for key in actual[0] if key.endswith("_ns")})
    # Normalizing numeric strings handles medians written as 0 versus 0.0.
    def normalized(value):
        try:
            return float(value)
        except ValueError:
            return value

    def counts(rows):
        return Counter(tuple(normalized(row[key]) for key in fields) for row in rows)

    if counts(actual) != counts(reference):
        raise ValueError(f"{job}: deterministic fields differ; fields = {fields}")
    print(f"{job}: {len(actual)} records match all deterministic reference fields")
