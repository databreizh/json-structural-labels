"""Rebuild the two manuscript figures from frozen references in a new folder."""
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from reproduce import ROOT, environment

directory = ROOT / "runs" / ("figures-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))
directory.mkdir(parents=True)
global_dir = directory / "global"
shutil.copytree(ROOT / "experiments" / "global", global_dir,
                ignore=shutil.ignore_patterns("__pycache__"))
for system in ("linux", "windows"):
    shutil.copytree(ROOT / "reference" / "global" / system, global_dir / system)
(global_dir / "figures").mkdir(exist_ok=True)
subprocess.run([sys.executable, str(global_dir / "compare.py")], check=True,
               env=environment(global_dir, "full", "global"))
scale_dir = ROOT / "experiments" / "scale"
subprocess.run([sys.executable, str(scale_dir / "analyze_scale.py"),
                str(ROOT / "reference" / "scale" / "measurements.csv"),
                str(directory / "scale_tradeoff.pdf")],
               env=environment(scale_dir, "full", "scale"), check=True,
               stdout=subprocess.DEVNULL)
shutil.copy2(global_dir / "figures" / "dewey_dde_crossover.pdf", directory)
print(directory)
