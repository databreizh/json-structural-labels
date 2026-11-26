# JSON structural labels

Reproducibility artifact for **When Maintenance Strategy Reverses the Choice
of JSON Structural Labels**.

A common SQLite secondary index supports experiments on structural labeling,
local updates, whole-tree label maintenance, and indexed descendant retrieval.

## Start on Windows

Use **Python 3.10 or newer**, with assertions enabled. The benchmarks and tests
use the Python standard library. Matplotlib is optional for rebuilding figures.

Extract this folder to `C:\json\json-labels-artifact`, open **cmd.exe** and run:

```bat
cd /d C:\json\json-labels-artifact
python -m unittest discover -s tests -v
python verify_reference.py
python reproduce.py --profile smoke
```

The smoke profile executes all nine campaigns with reduced repetitions or sizes.
It checks file loading, label consistency, SQL contents, result cardinalities and
summary generation. It is intended for checking the installation.

Then reproduce the complete measurement protocol:

```bat
python reproduce.py --profile full
```

Each stage prints its name and the number of validated CSV records. The full run
includes fresh SQLite databases and the 100,000-node cases. Allow several minutes
or more, depending on the computer and storage. Keep the terminal open until the
final results path appears.

## Send the results back

Every run creates a separate timestamped folder under `runs`. For example:

```bat
python bundle_results.py runs\20261120T140000000000Z-full
```

Replace the example folder with the path printed by the runner. Before packaging,
you can compare the deterministic counters against the reference with
`python compare_results.py runs\20261120T140000000000Z-full`.
Send the resulting
ZIP. It includes CSV files, logs, the exact code used by each stage and
`report.json` with the Python/SQLite/platform information.

A successful full run reports **validated** for every campaign in `report.json`.
Latency values are expected to vary with the machine and its load. The checks
validate the experimental protocol and the logical results.

## Run selected campaigns

```bat
python reproduce.py --profile full --only objects profile
python reproduce.py --profile full --only local read_write
```

Linux and macOS use the same Python commands. Each output folder must be new.
If a child process fails, the runner returns an error and records it in
`report.json`. Inspect that campaign's `run.log`. Re-run the failed campaign
with `--only` into a new output folder.

## Campaigns

| Name | Full data rows | Experiment |
|---|---:|---|
| `flask_sweep` | 2,100 | Nested array size and position, Flask |
| `nyc_sweep` | 1,350 | Nested array size and position, NYC 311 |
| `synthetic` | 2,400 | Repeated hotspot insertions, ten variants |
| `global` | 540 | Paired whole-tree Dewey–DDE comparison |
| `local` | 2,430 | Local Dewey/DDE/ORDPATH, head/middle/tail |
| `read_write` | 840 | 504 edits and 336 query timing records |
| `scale` | 432 | Tree size × shifted suffix, global/local |
| `objects` | 360 | Object keys up to 100,000 nodes, 15 repetitions |
| `profile` | 18 | Instrumented global label construction |

Each read query timing record averages 50 executions.
Raw data row counts exclude the CSV header.

## Repository layout

- `reproduce.py` orchestrates campaigns, validates inputs and records the environment.
- `verify_reference.py` recomputes the published summaries from the reference CSVs.
- `experiments/` preserves the independently runnable campaign implementations.
- `data/` contains the two frozen exports and their SHA-256 digests.
- `reference/` contains the original measurements and summaries.
- `paper/` contains the anonymous LNCS manuscript, bibliography, class and figures.
- `tests/` checks tree relationships, edit histories, hashing and indexed descendants.
- `docs/` explains measurement boundaries, provenance and reproduction.
- `runs/` is created locally and excluded from Git.

The full protocol retains the original seeds, conditions and repetitions.
The smoke profile changes these explicitly through environment variables in
isolated subprocesses. It writes separate results and leaves reference CSVs intact.

## Regenerate figures

```bat
python -m pip install -r requirements-figures.txt
python figures.py
```

Figures are regenerated from the frozen reference data under `runs/figures`.
The LNCS manuscript can be built with a standard LaTeX distribution:

```bat
cd paper
latexmk -pdf AnnotationJson_DASFAA2027_v9.tex
```

## Interpretation and scope

Dewey, DDE and ORDPATH are the focal methods. Ten variants are included in the
exploratory insertion experiment. All schemes use stable internal node IDs.
The original per-campaign files are retained to make the published protocol
traceable. Changes to the algorithms should be evaluated as a new experiment.

See [Measurement protocol](docs/PROTOCOL.md),
[Data provenance](docs/DATA.md) and [Validation](docs/VALIDATION.md).

This directory is ready to initialize as a Git repository. Publishing and the
choice of a distribution license are left to the project owner.
