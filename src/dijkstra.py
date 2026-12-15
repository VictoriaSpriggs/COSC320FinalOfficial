from __future__ import annotations

import heapq
import math
from typing import Dict, List, Set, Tuple

from src.graph import TransitGraph


def dijkstra_shortest_path(
    graph: TransitGraph,
    source: str,
    target: str | None = None,
) -> Dict[str, object]:
    """Priority-queue Dijkstra rejecting negative weights with deterministic tie-breaking. O((V + E) log V)."""
    if source not in graph.adj_list:
        raise KeyError(f"Unknown source vertex: {source}")
    if target is not None and target not in graph.adj_list:
        raise KeyError(f"Unknown target vertex: {target}")

    for u, nbrs in graph.adj_list.items():
        for v, w, _mode, eid in nbrs:
            if w < 0:
                raise ValueError(f"Negative weight {w} on arc ({u} -> {v}, edge {eid})")

    dist: Dict[str, float] = {vid: math.inf for vid in graph.vertex_order}
    prev_vertex: Dict[str, str | None] = {vid: None for vid in graph.vertex_order}
    prev_edge: Dict[str, str | None] = {vid: None for vid in graph.vertex_order}
    finalized: Set[str] = set()

    dist[source] = 0.0
    pq: List[Tuple[float, str, str]] = [(0.0, source, "")]

    while pq:
        d_u, u, _eid = heapq.heappop(pq)
        if u in finalized or d_u > dist[u]:
            continue
        finalized.add(u)
        if target is not None and u == target:
            break

        for v, w, _mode, eid in graph.adj_list[u]:
            if v in finalized:
                continue
            nd = d_u + w
            prev_best = (dist[v], prev_vertex[v] or "", prev_edge[v] or "")
            cand_best = (nd, u, eid)
            if nd < dist[v] or (
                math.isclose(nd, dist[v], rel_tol=0.0, abs_tol=1e-12) and cand_best < prev_best
            ):
                dist[v] = nd
                prev_vertex[v] = u
                prev_edge[v] = eid
                heapq.heappush(pq, (nd, v, eid))

    paths: Dict[str, List[str]] = {}
    edge_paths: Dict[str, List[str]] = {}
    for vid in graph.vertex_order:
        if math.isinf(dist[vid]):
            paths[vid] = []
            edge_paths[vid] = []
            continue
        v_chain: List[str] = []
        e_chain: List[str] = []
        curr: str | None = vid
        while curr is not None:
            v_chain.append(curr)
            if prev_edge[curr]:
                e_chain.append(prev_edge[curr])
            curr = prev_vertex[curr]
        v_chain.reverse()
        e_chain.reverse()
        paths[vid] = v_chain
        edge_paths[vid] = e_chain

    return {
        "source": source,
        "target": target,
        "distances": dist,
        "paths": paths,
        "edge_paths": edge_paths,
        "finalized_order": sorted(finalized),
    }
