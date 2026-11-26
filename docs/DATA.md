# Frozen input data

The artifact uses exports supplied for this study.

| File | Records | Source |
|---|---:|---|
| `github_issues.json` | 32 | GitHub REST API, public pallets/flask issues, pull requests removed |
| `nyc311_200.json` | 200 | NYC Open Data, resource erm2-nwe9 |

GitHub collection request:
https://api.github.com/repos/pallets/flask/issues?state=all&per_page=100&page=1

NYC request:
https://data.cityofnewyork.us/resource/erm2-nwe9.json?$limit=200&$order=unique_key

The frozen files preserve the data actually used. Reissuing an API request can
produce different content. `data/sha256.json` records the hashes checked before
each run. Source data retains its original provenance and terms. The project has
not assigned a new license to those exports.

Source code and reference measurements were recovered from the retained v9
source archive, SHA-256:
`14a25aa825db198842f3629ba7db6bf808feff0a68598977f85b878faab3e1fb`.

The Flask and NYC width/position sweeps and the synthetic hotspot measurements
come from their preceding campaign directories. They are retained alongside
the v9 comparisons because the manuscript cites those experiments.

The repository introduces orchestration, explicit smoke configuration, tests,
checksums and documentation. Algorithm and SQL bodies retain their campaign
implementations. Full-size condition constants and random seeds are preserved.
