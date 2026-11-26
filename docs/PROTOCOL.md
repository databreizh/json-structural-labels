# Measurement protocol

The original experiment implementations from the v9 source package are retained
in isolated campaign directories. Each child process imports its campaign's own
modules. The runner adds the common read/write implementation to Python's search
path where the original scale and object scripts require it.

## Update measurements

SQLite uses `journal_mode=DELETE` and `synchronous=FULL`. Every single-edit
replication starts with a new database. The read/write sequence shares one
database for its 12 edits within a replication. Setup and verification are outside
the timed region. Label validation and index validation run with assertions.
The launcher rejects Python optimized mode, which would suppress these checks.

Timers and label encodings differ between historical campaigns. The scale and
object experiments deliberately share encoding and timing boundaries between
their global and local modes. Consult each script and the manuscript before
combining timing columns from different campaigns.

The SQLite phase includes serialization and commit. Logical rewrite counts
refer to changed existing rows, excluding additions and deletions. They do not
count page writes, bytes flushed, or filesystem sync operations.

## Queries

The read/write campaign verifies B-tree search plans with EXPLAIN QUERY PLAN.
Queries return node IDs, with pre-encoded keys and warm connections. Descendant
retrieval uses prefix ranges. The encoding does not implement document-order
sorting. Returned IDs are compared with an in-memory tree traversal.

## Uncertainty

The object experiment contains 15 matched repetitions per condition.
The fourth and twelfth sorted paired differences yield a pointwise interval
with nominal 96.48% coverage for the median under independent repetitions
with a common continuous distribution. IQR columns describe sample dispersion.
Reference summaries round values as in the original analysis.

## Machine metadata

Each run records Python, SQLite and operating-system information. Hardware,
virtualization, storage, antivirus activity and background load can affect timing.
The standard library cannot reliably identify every storage device or CPU quota.
When sharing results, add the CPU model, RAM, storage type and whether the
machine was plugged in to the accompanying message if available.

The full run executes campaigns sequentially. Keep other intensive work paused
if you want stable latency estimates.

## Encodings and auxiliary structures

The ten representations expose different capabilities. The stable-path baseline
uses auxiliary navigation state whose maintenance is outside its path-index
timings. Hash-JSON includes a digest as well as a positional path. Prime products,
pointer strings, raw vector serialization and prefix-preserving keys have
different storage layouts. Key sizes refer to the experiment's serialized
representation, excluding IDs and SQLite page overhead.

Read/write and factorial experiments use prefix-preserving keys. DDE fractions
are normalized during this key encoding; global snapshot comparisons operate
on the raw label tuples. Earlier global/local campaigns use the serialization
specified in their original benchmark files.

The object-key experiment uses a lexicographic traversal convention. Inserting
a member can therefore shift dense labels even though JSON object membership
does not impose an application-level order.
