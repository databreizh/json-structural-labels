"""Validate both raw datasets, reproduce summaries and render the manuscript figure."""
import csv
import subprocess
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parent
SYSTEMS = ("linux", "windows")
CORPORA = ("Flask", "NYC 311")


def validated_summary(system):
    directory = ROOT / system
    computed = subprocess.check_output(
        [sys.executable, str(ROOT / "analyze.py")], cwd=directory, text=True
    )
    recorded = (directory / "summary.csv").read_text(encoding="utf-8-sig")
    if computed.splitlines() != recorded.splitlines():
        raise ValueError(f"{system}: summary differs from the raw measurements")
    return list(csv.DictReader(computed.splitlines()))


def main():
    fig, axes = plt.subplots(2, 2, figsize=(8.4, 4.65), sharex=True, sharey=True)
    fig.subplots_adjust(left=.105, right=.975, top=.85, bottom=.13, hspace=.31, wspace=.12)
    for row, system in enumerate(SYSTEMS):
        summary = validated_summary(system)
        for col, corpus in enumerate(CORPORA):
            ax = axes[row, col]
            records = [r for r in summary if r["corpus"] == corpus]
            x = [int(r["dewey_rewrites"]) for r in records]

            def values(key):
                return [float(r[key]) for r in records]

            ax.fill_between(x, values("total_q1_ms"), values("total_q3_ms"),
                            color="#245ea9", alpha=.18)
            ax.plot(x, values("total_delta_ms"), "o-", color="#245ea9", ms=3)
            ax.plot(x, values("label_delta_ms"), "--", color="#a64516")
            ax.plot(x, values("index_delta_ms"), ":", color="#237461", lw=1.8)
            ax.axhline(0, color="#515660", lw=.7)
            ax.set_title(f"{corpus} / {system.title()}", fontsize=12)
            ax.grid(axis="y", alpha=.2)
            ax.tick_params(labelsize=11)
    fig.supxlabel("Existing entries rewritten by Dewey", fontsize=12, y=.035)
    fig.supylabel("Paired difference (Dewey − DDE), ms", fontsize=12, x=.018)
    fig.legend(handles=[
        Line2D([], [], color="#245ea9", marker="o", markersize=3, label="Total median"),
        Patch(facecolor="#245ea9", alpha=.18, label="Total IQR"),
        Line2D([], [], color="#a64516", ls="--", label="Label computation"),
        Line2D([], [], color="#237461", ls=":", label="SQLite phase"),
    ], loc="upper center", ncol=4, frameon=False, fontsize=11)
    fig.savefig(ROOT / "figures" / "dewey_dde_crossover.pdf")


if __name__ == "__main__":
    main()
