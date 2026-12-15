from __future__ import annotations

from typing import Dict, List, Set, Tuple

from src.graph import TransitGraph


def bridges_and_articulation_points(graph: TransitGraph) -> Dict[str, object]:
    """Iterative low-link DFS on collapsed simple undirected projection. O(V + E_proj)."""
    adj = graph.undirected_projection()
    disc: Dict[str, int] = {}
    low: Dict[str, int] = {}
    parent: Dict[str, str | None] = {}
    bridges: Set[Tuple[str, str]] = set()
    articulation_points: Set[str] = set()
    timer = 0

    for root in graph.vertex_order:
        if root in disc:
            continue
        timer += 1
        disc[root] = low[root] = timer
        parent[root] = None
        root_children = 0
        stack: List[Tuple[str, object]] = [(root, iter(adj[root]))]

        while stack:
            u, nbr_iter = stack[-1]
            try:
                v = next(nbr_iter)
                if v == parent.get(u):
                    continue
                if v not in disc:
                    timer += 1
                    disc[v] = low[v] = timer
                    parent[v] = u
                    if u == root:
                        root_children += 1
                    stack.append((v, iter(adj[v])))
                elif disc[v] < low[u]:
                    low[u] = disc[v]
            except StopIteration:
                stack.pop()
                p = parent.get(u)
                if p is not None:
                    if low[u] < low[p]:
                        low[p] = low[u]
                    if p != root and low[u] >= disc[p]:
                        articulation_points.add(p)
                    if low[u] > disc[p]:
                        a, b = sorted((p, u))
                        bridges.add((a, b))

        if root_children >= 2:
            articulation_points.add(root)

    return {
        "bridges": sorted(bridges),
        "articulation_points": sorted(articulation_points),
        "disc": disc,
        "low": low,
    }
