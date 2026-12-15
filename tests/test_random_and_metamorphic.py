from __future__ import annotations

import math
import random
from pathlib import Path
import pytest

from src.constrained import max_transfer_shortest_path
from src.dijkstra import dijkstra_shortest_path
from src.graph import EdgeRecord, TransitGraph
from tests.oracle import brute_force_shortest_path


def _random_graph(rng: random.Random, n: int = 6, p: float = 0.45) -> TransitGraph:
    verts = [f"V{i}" for i in range(n)]
    modes = ["bus", "light_rail"]
    edges = []
    eid = 0
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < p:
                eid += 1
                w = round(rng.uniform(0.5, 10.0), 2)
                direction = "bidirectional" if rng.random() < 0.7 else "one-way"
                edges.append(
                    EdgeRecord(
                        f"E{eid}",
                        verts[i],
                        verts[j],
                        direction,
                        rng.choice(modes),
                        w,
                        "assumed",
                        "SRC_RNG",
                        "2026-12-03",
                        "seeded test",
                    )
                )
    return TransitGraph.from_records(verts, edges=edges)


def test_twenty_five_seeded_graphs_oracle_and_conditional_metamorphic() -> None:
    for seed in range(100, 125):
        rng = random.Random(seed)
        g = _random_graph(rng, n=6, p=0.45)

        d_res = dijkstra_shortest_path(g, "V0", "V5")
        o_res = brute_force_shortest_path(g, "V0", "V5")
        assert math.isclose(float(d_res["distances"]["V5"]), float(o_res["cost"]), abs_tol=1e-7)

        base_cost = float(d_res["distances"]["V5"])
        extra_edge = EdgeRecord(
            "E_ADD", "V0", "V5", "one-way", "bus", 1.0, "assumed", "SRC_META", "2026-12-03", "metamorphic add"
        )
        g_plus = TransitGraph.from_records(g.vertex_order, g.vertices, g.edges + [extra_edge])
        plus_cost = float(dijkstra_shortest_path(g_plus, "V0", "V5")["distances"]["V5"])
        assert plus_cost <= base_cost + 1e-9

        if g.edges:
            first_e = g.edges[0]
            heavier = [
                EdgeRecord(
                    e.edge_id,
                    e.u,
                    e.v,
                    e.direction,
                    e.mode,
                    e.travel_time_min + 3.0 if e.edge_id == first_e.edge_id else e.travel_time_min,
                    e.value_type,
                    e.source_id,
                    e.retrieval_date,
                    e.derivation,
                )
                for e in g.edges
            ]
            g_heavier = TransitGraph.from_records(g.vertex_order, g.vertices, heavier)
            heavier_cost = float(dijkstra_shortest_path(g_heavier, "V0", "V5")["distances"]["V5"])
            assert heavier_cost >= base_cost - 1e-9

        c0 = float(max_transfer_shortest_path(g, "V0", "V5", max_transfers=0)["total_time"])
        c2 = float(max_transfer_shortest_path(g, "V0", "V5", max_transfers=2)["total_time"])
        assert c2 <= c0 + 1e-9


def test_empty_and_malformed_inputs_rejected(tmp_path: Path) -> None:
    empty_v = tmp_path / "vertices.csv"
    empty_e = tmp_path / "edges.csv"
    empty_v.write_text("vertex_id,name\n", encoding="utf-8")
    empty_e.write_text("edge_id,u,v,direction,mode,travel_time_min\n", encoding="utf-8")
    g_empty = TransitGraph.from_csv_files(empty_v, empty_e)
    assert g_empty.vertex_order == []
    assert g_empty.physical_connection_count() == 0

    bad_e = tmp_path / "bad_edges.csv"
    bad_e.write_text("edge_id,u,v,direction,mode,travel_time_min\nE1,V0,V1,one-way,bus,abc\n", encoding="utf-8")
    v_ok = tmp_path / "v_ok.csv"
    v_ok.write_text("vertex_id,name\nV0,Stop0\nV1,Stop1\n", encoding="utf-8")
    with pytest.raises(ValueError):
        TransitGraph.from_csv_files(v_ok, bad_e)
