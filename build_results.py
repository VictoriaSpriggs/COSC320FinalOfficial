from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.analysis.resilience import evaluate_interventions, verify_cuts_by_deletion
from src.analysis.routing_study import run_constrained_comparison, run_routing_investigation
from src.analysis.scenarios import run_controlled_scenarios
from src.graph import TransitGraph


def main() -> None:
    out_dir = ROOT / "results"
    out_dir.mkdir(parents=True, exist_ok=True)

    g = TransitGraph.from_csv_files(ROOT / "data" / "vertices.csv", ROOT / "data" / "edges.csv")
    od_pairs = [("V01", "V20"), ("V30", "V29"), ("V02", "V10"), ("V04", "V19")]

    routing_rows = run_routing_investigation(g)
    constrained_row = run_constrained_comparison(g, "V01", "V20", max_transfers=1)
    resilience_rows = evaluate_interventions(g, od_pairs)
    scenario_rows = run_controlled_scenarios(g, od_pairs, seed=320)
    cut_verification = verify_cuts_by_deletion(g)

    def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
        if not rows:
            return
        headers = list(rows[0].keys())
        lines = [",".join(headers)]
        for r in rows:
            lines.append(",".join(str(r[h]).replace(",", ";") for h in headers))
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    write_csv(out_dir / "routing_results.csv", routing_rows)
    write_csv(out_dir / "resilience_results.csv", resilience_rows)
    write_csv(out_dir / "scenario_results.csv", scenario_rows)

    summary = g.storage_comparison()
    summary["constrained_comparison"] = constrained_row
    summary["cut_verification"] = cut_verification
    (out_dir / "graph_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    manifest = {
        "project": "COSC 320 Fall 2026 Final Project",
        "author": "Victoria Marie Spriggs",
        "python_version": sys.version.split()[0],
        "random_seeds": {"random_tests": list(range(100, 125)), "scenario_seed": 320},
        "artifacts": [
            "results/graph_summary.json",
            "results/routing_results.csv",
            "results/resilience_results.csv",
            "results/scenario_results.csv",
        ],
        "regenerate_command": "python build_results.py",
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("Generated results and manifest in results/.")


if __name__ == "__main__":
    main()
