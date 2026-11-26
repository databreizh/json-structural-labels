# Validation performed before delivery

The runner completed all nine campaigns under Linux with Python 3.12.14
and SQLite 3.53.1. The full run generated 10,470 validated measurement rows.
The deterministic columns of every non-profiling campaign match the frozen
reference measurements. Profiling uses the same fixture with checks on the
phase sums and expected rewrite counts.

The smoke run completed all nine reduced campaigns with 888 rows. Four
unittest checks passed, including tree ancestry after edits, subtree hashing,
stable structural paths and descendant ranges after dynamic insertions.

All published reference summaries were recomputed from raw CSVs and matched.
Both manuscript figures were regenerated successfully. The result ZIP utility
was exercised on a completed smoke run.

Reports are included under validation/. These validation runs took place on
Linux. The Windows commands are prepared for the user's retest. The artifact
uses subprocess argument lists and pathlib throughout the runner.

The full validation run preceded a metadata-only enhancement to the launcher
that adds input/source hashes and elapsed times to subsequent reports. The
benchmark algorithms and full condition settings were the same.

The delivered archive was extracted into a clean path containing spaces.
Reference verification and all nine smoke campaigns passed from that copy.
Git staging preserved the frozen JSON checksums, including the CRLF export.
