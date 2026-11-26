"""Create a portable ZIP containing all results from a completed or failed run."""
import argparse
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("run", type=Path)
args = parser.parse_args()
run = args.run.resolve()
report = run / "report.json"
if not report.is_file():
    parser.error("Choose a run folder containing report.json")
json.loads(report.read_text(encoding="utf-8"))
output = run.with_suffix(".zip")
if output.exists():
    parser.error(f"Archive already exists: {output}")
with ZipFile(output, "w", ZIP_DEFLATED) as archive:
    for path in sorted(run.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            archive.write(path, path.relative_to(run.parent))
print(output)
