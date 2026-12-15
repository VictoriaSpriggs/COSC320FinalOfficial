from __future__ import annotations

import math
from typing import Dict, List, Set

from src.graph import TransitGraph


def brute_force_shortest_path(
    graph: TransitGraph,
    source: str,
    target: str,
    max_transfers: int | None = None,
) -> Dict[str, object]:
    if source == target and (max_transfers is None or max_transfers >= 0):
        return {"cost": 0.0, "path": [source], "transfers": 0}

    best_cost = math.inf
    best_path: List[str] = []
    best_transfers = 0

    def walk(curr: str, visited: Set[str], path: List[str], modes: List[str], cost: float) -> None:
        nonlocal best_cost, best_path, best_transfers
        if cost >= best_cost:
            return
        if curr == target and len(path) > 1:
            t_cnt = sum(1 for i in range(1, len(modes)) if modes[i] != modes[i - 1])
            if max_transfers is None or t_cnt <= max_transfers:
                best_cost = cost
                best_path = list(path)
                best_transfers = t_cnt
            return
        for nxt, w, mode, _eid in graph.adj_list[curr]:
            if nxt in visited:
                continue
            n_modes = modes + [mode]
            if max_transfers is not None:
                if sum(1 for i in range(1, len(n_modes)) if n_modes[i] != n_modes[i - 1]) > max_transfers:
                    continue
            visited.add(nxt)
            path.append(nxt)
            walk(nxt, visited, path, n_modes, cost + w)
            path.pop()
            visited.remove(nxt)

    walk(source, {source}, [source], [], 0.0)
    return {
        "cost": best_cost,
        "path": best_path,
        "transfers": best_transfers if not math.isinf(best_cost) else None,
    }
