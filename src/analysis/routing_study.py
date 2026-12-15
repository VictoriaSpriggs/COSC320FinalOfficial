from __future__ import annotations

import math
from typing import Dict, List

from src.constrained import max_transfer_shortest_path
from src.dijkstra import dijkstra_shortest_path
from src.graph import TransitGraph


def recompute_path_weight(graph: TransitGraph, path: List[str]) -> float:
    if len(path) <= 1:
        return 0.0
    total = 0.0
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        weights = [w for dst, w, _m, _e in graph.adj_list[u] if dst == v]
        if not weights:
            return math.inf
        total += min(weights)
    return total


def run_routing_investigation(graph: TransitGraph) -> List[Dict[str, object]]:
    questions = [
        ("Q1_cross_mode", "V01", "V20", "Cross-mode Penn Station to Inner Harbor trip"),
        ("Q2_corridor_span", "V30", "V29", "West-to-east corridor trip"),
        ("Q3_hub_access", "V02", "V10", "North Ave to Camden Yards via central corridor"),
        ("Q4_alt_paths", "V04", "V19", "Cultural Center to Charles & Pratt"),
    ]
    rows: List[Dict[str, object]] = []
    for qid, src, dst, rationale in questions:
        res = dijkstra_shortest_path(graph, src, dst)
        path = list(res["paths"][dst])
        cost = float(res["distances"][dst])
        recomputed = recompute_path_weight(graph, path)
        rows.append(
            {
                "question_id": qid,
                "origin": src,
                "destination": dst,
                "rationale": rationale,
                "path": " -> ".join(path),
                "dijkstra_cost": cost,
                "recomputed_cost": recomputed,
                "exact_match": math.isclose(cost, recomputed, abs_tol=1e-9),
            }
        )
    return rows


def run_constrained_comparison(
    graph: TransitGraph, src: str = "V01", dst: str = "V20", max_transfers: int = 1
) -> Dict[str, object]:
    unc = dijkstra_shortest_path(graph, src, dst)
    con = max_transfer_shortest_path(graph, src, dst, max_transfers=max_transfers)
    return {
        "origin": src,
        "destination": dst,
        "max_transfers": max_transfers,
        "unconstrained_cost": unc["distances"][dst],
        "unconstrained_path": unc["paths"][dst],
        "constrained_cost": con["total_time"],
        "constrained_path": con["path"],
        "transfers_used": con["transfers_used"],
    }
