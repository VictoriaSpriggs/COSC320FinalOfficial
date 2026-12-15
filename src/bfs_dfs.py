from __future__ import annotations

from collections import deque
from typing import Dict, List, Set

from src.graph import TransitGraph


def bfs_traversal(graph: TransitGraph, start: str) -> Dict[str, object]:
    """Deterministic breadth-first traversal using sorted neighbor IDs. O(V + E)."""
    if start not in graph.adj_list:
        raise KeyError(f"Unknown vertex: {start}")
    visited: Set[str] = {start}
    order: List[str] = []
    parent: Dict[str, str | None] = {start: None}
    hops: Dict[str, int] = {start: 0}
    queue: deque[str] = deque([start])

    while queue:
        u = queue.popleft()
        order.append(u)
        seen_nbrs: Set[str] = set()
        for v, _w, _mode, _eid in graph.adj_list[u]:
            if v in seen_nbrs:
                continue
            seen_nbrs.add(v)
            if v not in visited:
                visited.add(v)
                parent[v] = u
                hops[v] = hops[u] + 1
                queue.append(v)

    return {"order": order, "parent": parent, "hops": hops}


def bfs_full_graph(graph: TransitGraph) -> List[List[str]]:
    visited: Set[str] = set()
    components: List[List[str]] = []
    for v in graph.vertex_order:
        if v not in visited:
            res = bfs_traversal(graph, v)
            comp = list(res["order"])
            visited.update(comp)
            components.append(comp)
    return components


def dfs_traversal(graph: TransitGraph, start: str) -> Dict[str, object]:
    """Iterative deterministic depth-first traversal using sorted neighbor IDs. O(V + E)."""
    if start not in graph.adj_list:
        raise KeyError(f"Unknown vertex: {start}")
    visited: Set[str] = set()
    order: List[str] = []
    parent: Dict[str, str | None] = {start: None}
    stack: List[str] = [start]

    while stack:
        u = stack.pop()
        if u in visited:
            continue
        visited.add(u)
        order.append(u)
        nbr_ids: List[str] = []
        seen_nbrs: Set[str] = set()
        for v, _w, _mode, _eid in graph.adj_list[u]:
            if v not in seen_nbrs and v not in visited:
                seen_nbrs.add(v)
                nbr_ids.append(v)
        for v in sorted(nbr_ids, reverse=True):
            if v not in parent:
                parent[v] = u
            stack.append(v)

    return {"order": order, "parent": parent}


def dfs_full_graph(graph: TransitGraph) -> List[List[str]]:
    visited: Set[str] = set()
    components: List[List[str]] = []
    for v in graph.vertex_order:
        if v not in visited:
            res = dfs_traversal(graph, v)
            comp = list(res["order"])
            visited.update(comp)
            components.append(comp)
    return components
