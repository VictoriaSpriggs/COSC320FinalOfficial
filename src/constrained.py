from __future__ import annotations

import heapq
import math
from typing import Dict, List, Tuple

from src.graph import TransitGraph


def max_transfer_shortest_path(
    graph: TransitGraph,
    source: str,
    target: str,
    max_transfers: int,
) -> Dict[str, object]:
    """Shortest path over expanded states (vertex, transfers_used, last_mode)."""
    if source not in graph.adj_list or target not in graph.adj_list:
        raise KeyError("Source or target vertex not found.")
    if max_transfers < 0:
        raise ValueError("max_transfers must be >= 0.")

    for u, nbrs in graph.adj_list.items():
        for v, w, _mode, eid in nbrs:
            if w < 0:
                raise ValueError(f"Negative weight {w} on edge {eid}")

    start_state = (source, 0, None)
    best_cost: Dict[Tuple[str, int, str | None], float] = {start_state: 0.0}
    parent: Dict[
        Tuple[str, int, str | None], Tuple[Tuple[str, int, str | None] | None, str | None]
    ] = {start_state: (None, None)}

    pq: List[Tuple[float, int, str, str]] = [(0.0, 0, source, "")]
    finalized: set[Tuple[str, int, str | None]] = set()

    while pq:
        cost, t_used, u, mode_key = heapq.heappop(pq)
        last_mode = None if mode_key == "" else mode_key
        state = (u, t_used, last_mode)
        if state in finalized or cost > best_cost.get(state, math.inf):
            continue
        finalized.add(state)

        for v, w, edge_mode, eid in graph.adj_list[u]:
            next_t = t_used if (last_mode is None or edge_mode == last_mode) else t_used + 1
            if next_t > max_transfers:
                continue
            next_state = (v, next_t, edge_mode)
            nc = cost + w
            if nc < best_cost.get(next_state, math.inf):
                best_cost[next_state] = nc
                parent[next_state] = (state, eid)
                heapq.heappush(pq, (nc, next_t, v, edge_mode))

    winning_state: Tuple[str, int, str | None] | None = None
    winning_cost = math.inf
    for (vid, t_used, lmode), c in best_cost.items():
        if vid == target and t_used <= max_transfers and c < winning_cost:
            winning_cost = c
            winning_state = (vid, t_used, lmode)

    if winning_state is None or math.isinf(winning_cost):
        return {
            "source": source,
            "target": target,
            "max_transfers": max_transfers,
            "feasible": False,
            "total_time": math.inf,
            "transfers_used": None,
            "path": [],
            "edges": [],
        }

    verts_rev: List[str] = []
    edges_rev: List[str] = []
    curr: Tuple[str, int, str | None] | None = winning_state
    while curr is not None:
        verts_rev.append(curr[0])
        prev_s, eid = parent[curr]
        if eid:
            edges_rev.append(eid)
        curr = prev_s

    verts_rev.reverse()
    edges_rev.reverse()
    return {
        "source": source,
        "target": target,
        "max_transfers": max_transfers,
        "feasible": True,
        "total_time": winning_cost,
        "transfers_used": winning_state[1],
        "path": verts_rev,
        "edges": edges_rev,
    }
