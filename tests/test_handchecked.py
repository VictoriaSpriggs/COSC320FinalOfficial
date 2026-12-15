from __future__ import annotations

import math
import pytest

from src.analysis.resilience import verify_cuts_by_deletion
from src.bfs_dfs import bfs_traversal, dfs_traversal
from src.bridges import bridges_and_articulation_points
from src.constrained import max_transfer_shortest_path
from src.dijkstra import dijkstra_shortest_path
from src.graph import EdgeRecord, TransitGraph
from tests.oracle import brute_force_shortest_path


def _edge(
    eid: str, u: str, v: str, w: float, direction: str = "bidirectional", mode: str = "bus"
) -> EdgeRecord:
    return EdgeRecord(eid, u, v, direction, mode, w, "assumed", "SRC_TEST", "2026-12-03", "unit test")


def test_eight_handchecked_cases_and_cut_deletion() -> None:
    # 1. Single vertex
    g1 = TransitGraph.from_records(["A"], edges=[])
    assert dijkstra_shortest_path(g1, "A")["distances"]["A"] == 0.0
    assert bridges_and_articulation_points(g1)["bridges"] == []

    # 2. Disconnected graph
    g2 = TransitGraph.from_records(["A", "B", "C"], edges=[_edge("E1", "A", "B", 3.0)])
    assert math.isinf(dijkstra_shortest_path(g2, "A")["distances"]["C"])
    assert len(g2.weakly_connected_components()) == 2

    # 3. Zero-weight edges
    g3 = TransitGraph.from_records(
        ["A", "B", "C"], edges=[_edge("E1", "A", "B", 0.0), _edge("E2", "B", "C", 2.0)]
    )
    assert dijkstra_shortest_path(g3, "A", "C")["distances"]["C"] == 2.0

    # 4. Tie paths
    g4 = TransitGraph.from_records(
        ["A", "B", "C", "D"],
        edges=[
            _edge("E1", "A", "B", 2.0),
            _edge("E2", "B", "D", 3.0),
            _edge("E3", "A", "C", 1.0),
            _edge("E4", "C", "D", 4.0),
        ],
    )
    assert dijkstra_shortest_path(g4, "A", "D")["distances"]["D"] == 5.0

    # 5. Parallel arcs
    g5 = TransitGraph.from_records(
        ["A", "B", "C"],
        edges=[
            _edge("E1", "A", "B", 4.0, mode="bus"),
            _edge("E2", "A", "B", 2.0, mode="light_rail"),
            _edge("E3", "B", "C", 3.0, mode="bus"),
            _edge("E4", "A", "C", 6.0, mode="bus"),
        ],
    )
    cuts5 = bridges_and_articulation_points(g5)
    assert cuts5["bridges"] == []
    v5 = verify_cuts_by_deletion(g5)
    assert all(ok for _b, _c, ok in v5["bridge_checks"])
    assert all(ok for _a, _c, ok in v5["ap_checks"])

    # 6. Path graph (all edges are bridges)
    g6 = TransitGraph.from_records(
        ["1", "2", "3", "4"],
        edges=[_edge("E1", "1", "2", 1.0), _edge("E2", "2", "3", 1.0), _edge("E3", "3", "4", 1.0)],
    )
    assert len(bridges_and_articulation_points(g6)["bridges"]) == 3

    # 7. Cycle graph (no bridges or articulation points)
    g7 = TransitGraph.from_records(
        ["1", "2", "3", "4"],
        edges=[
            _edge("E1", "1", "2", 1.0),
            _edge("E2", "2", "3", 1.0),
            _edge("E3", "3", "4", 1.0),
            _edge("E4", "4", "1", 1.0),
        ],
    )
    cuts7 = bridges_and_articulation_points(g7)
    assert cuts7["bridges"] == []
    assert cuts7["articulation_points"] == []

    # 8. Star graph (center is articulation point)
    g8 = TransitGraph.from_records(
        ["C", "L1", "L2", "L3"],
        edges=[_edge("E1", "C", "L1", 1.0), _edge("E2", "C", "L2", 2.0), _edge("E3", "C", "L3", 3.0)],
    )
    assert "C" in bridges_and_articulation_points(g8)["articulation_points"]
    v8 = verify_cuts_by_deletion(g8)
    assert all(ok for _a, _c, ok in v8["ap_checks"])

    # Constrained route oracle verification & traversal checks
    c_res = max_transfer_shortest_path(g5, "A", "C", max_transfers=1)
    o_res = brute_force_shortest_path(g5, "A", "C", max_transfers=1)
    assert math.isclose(float(c_res["total_time"]), float(o_res["cost"]), abs_tol=1e-9)
    assert bfs_traversal(g4, "A")["order"][0] == "A"
    assert dfs_traversal(g4, "A")["order"][0] == "A"

    # Negative weight rejection
    g_pos = TransitGraph.from_records(["A", "B"], edges=[_edge("E_POS", "A", "B", 1.0)])
    g_pos.adj_list["A"] = [("B", -2.5, "bus", "E_NEG")]
    with pytest.raises(ValueError):
        dijkstra_shortest_path(g_pos, "A", "B")
