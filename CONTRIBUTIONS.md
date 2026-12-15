# Contributions Statement

- **Student:** Victoria Marie Spriggs (Solo)
- **Assigned & Completed Work:**
  - Data acquisition protocol, canonical transit datasets, row-level provenance log, and data quality analysis (`data/vertices.csv`, `data/edges.csv`, `data/source_log.csv`, `data/DATA_QUALITY.md`)
  - Graph data model, canonical CSV loader, adjacency list/matrix builder, and simple undirected projection (`src/graph.py`)
  - Graph algorithms implemented from scratch: BFS and DFS (`src/bfs_dfs.py`), priority-queue Dijkstra (`src/dijkstra.py`), max-transfer constrained shortest path (`src/constrained.py`), and iterative low-link bridge and articulation point detection (`src/bridges.py`)
  - Routing investigation, structural resilience interventions, and deterministic scenario experiments (`src/analysis/routing_study.py`, `src/analysis/resilience.py`, `src/analysis/scenarios.py`)
  - Independent validation suite: exhaustive brute-force oracle (`tests/oracle.py`), dataset integrity checks (`tests/test_data_checks.py`), 8 hand-checked edge-case graphs with cut-by-deletion verification (`tests/test_handchecked.py`), and 25 seeded random graphs with conditional metamorphic and adversarial input tests (`tests/test_random_and_metamorphic.py`)
  - Interactive visualization and routing application (`app/main.py`, `run_app.py`)
  - Mathematical formulation, proofs, counterexample, and worked synthetic traces (`docs/math/formulation_and_proofs.md`, `docs/math/worked_traces.md`)
  - Reproducible results generator and machine-readable manifest (`build_results.py`, `results/manifest.json`)
- **Evidence:** Git commit history in `COSC-320/Fall2026-TeamXX`, `tests/logs/pytest_run.log`, and `results/manifest.json`.
- **Signed Statement:** I, Victoria Marie Spriggs, attest that I independently completed, tested, and verified all work in this submission.
