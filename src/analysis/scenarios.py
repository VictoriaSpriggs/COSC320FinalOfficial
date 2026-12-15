from __future__ import annotations

from typing import Dict, List

from src.dijkstra import dijkstra_shortest_path
from src.graph import EdgeRecord, TransitGraph


def run_controlled_scenarios(
    base_graph: TransitGraph, od_pairs: List[tuple[str, str]], seed: int = 320
) -> List[Dict[str, object]]:
    _ = seed
    scenarios = {"optimistic": 0.85, "baseline": 1.00, "congested": 1.35}
    magnitudes = {"minor_25pct": 1.25, "moderate_50pct": 1.50, "severe_100pct": 2.00}
    disrupted_mode = "bus"

    ref = {
        (o, d): float(dijkstra_shortest_path(base_graph, o, d)["distances"][d])
        for o, d in od_pairs
    }
    rows: List[Dict[str, object]] = []
    for s_name, s_mult in scenarios.items():
        for m_name, m_mult in magnitudes.items():
            edges = [
                EdgeRecord(
                    edge_id=e.edge_id,
                    u=e.u,
                    v=e.v,
                    direction=e.direction,
                    mode=e.mode,
                    travel_time_min=e.travel_time_min * s_mult * (m_mult if e.mode == disrupted_mode else 1.0),
                    value_type=e.value_type,
                    source_id=e.source_id,
                    retrieval_date=e.retrieval_date,
                    derivation=e.derivation,
                )
                for e in base_graph.edges
            ]
            g_mod = TransitGraph.from_records(base_graph.vertex_order, base_graph.vertices, edges)
            diffs = {
                f"{o}->{d}": round(
                    float(dijkstra_shortest_path(g_mod, o, d)["distances"][d]) - ref[(o, d)],
                    2,
                )
                for o, d in od_pairs
            }
            rows.append(
                {
                    "seed": seed,
                    "scenario": s_name,
                    "scenario_mult": s_mult,
                    "magnitude": m_name,
                    "magnitude_mult": m_mult,
                    "diff_vs_baseline_min": str(diffs),
                }
            )
    return rows
