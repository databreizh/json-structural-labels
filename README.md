# JSON Structural Labels — Anonymous Artifact

Artifact accompanying:
Scheme or Implementation? Attributing the Maintenance Cost of JSON Structural Labels

## Requirements

Python 3.10 or later. The experiments use the Python standard library.
Matplotlib is optional and only needed to regenerate the factorial plot.

## Reproduction on Windows

From this directory, run:

    .\replay_all.bat data\github_issues.json data\nyc311_200.json

The batch script can be launched from PowerShell or cmd.exe.
Its internal redirections are handled by cmd.exe.

New results are written to replay/.
Run once in a fresh extraction to avoid overwriting earlier replay results.
Do not use Python optimization flags, because validation uses assertions.

## Contents

- benchmark_global: whole-tree maintenance.
- benchmark_local: local maintenance.
- benchmark_read_write: mixed edits and indexed reads.
- benchmark_scale: factorial document-size versus rewrite-volume experiment.
- benchmark_objects_v10: object-key insertions and constructor ablation.
- benchmark_space: label growth, index size, and positional access.
- data: frozen GitHub Issues and NYC 311 inputs.
- results/windows: the latest independently replayed Windows results.

CSV files shipped inside benchmark directories are supplied reference results.
Files under results/windows are a separate reproduction, not replacements
for the reference measurements or the numerical tables in the paper.

## Latest Windows reproduction

Python 3.14.0, SQLite 3.50.4, Windows 11.

Checked deterministic fields match the supplied Windows reference results:
900 object insertions, 432 factorial measurements, 2,430 local measurements,
840 mixed-operation measurements, 540 global measurements, and 135 space records.

Latency values vary between executions.
For the 100,000-node, 514-rewrite condition, the latest paired median
Dewey-minus-DDE differences are:

- Generic whole-tree constructor: -11.311 ms; interval [-44.716, 23.977].
- Specialized constructors: +27.689 ms; interval [11.588, 55.513].
- Local maintenance: +3.905 ms; interval [0.938, 8.790].

Positive differences favor DDE.
Intervals are the supplied pointwise order-statistic median intervals,
with nominal coverage 96.48% under the stated assumptions.

## Index-size limitation

The latest Windows space_sizes.csv contains empty index-size fields.
These values are unavailable, not zero.
Label sizes and rewrite counts were reproduced.
The separate sibling_index_size.txt contains its own size measurements.
A SQLite build supporting the dbstat virtual table is needed for the
main space experiment's index-size measurements.

## Preparation of this copy

Personal temporary-directory paths in environment files were redacted.
Blank CSV lines in the latest mixed summary were removed.
The mixed-summary writer uses explicit LF endings for future Windows runs.
Raw timings and deterministic measurements were not changed.

## Data

The GitHub input contains public issue records from the Flask project.
The NYC 311 input contains public service-request records.
These records are experimental inputs; names in their contents are not
artifact author declarations. Third-party data rights remain applicable.

## Anonymity

This distribution contains no Git history or personal repository URL.
It is intended for anonymous review.