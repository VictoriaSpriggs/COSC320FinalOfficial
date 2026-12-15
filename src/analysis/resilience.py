from __future__ import annotations

import copy
import math
from typing import Callable, Dict, List, Tuple

from src.bridges import bridges_and_articulation_points
from src.dijkstra import dijkstra_shortest_path
from src.graph import EdgeRecord, TransitGraph


def count_reachable_pairs(graph: TransitGraph) -> int:
    total = 0
    for u in graph.vertex_order:
        dists = dijkstra_shortest_path(graph, u)["distances"]
        for v in graph.vertex_order:
            if u != v and not math.isinf(dists[v]):
                total += 1
    return total


def verify_cuts_by_deletion(graph: TransitGraph) -> Dict[str, object]:
    base_comps = len(graph.weakly_connected_components())
    cuts = bridges_and_articulation_points(graph)
    bridges = list(cuts["bridges"])
    aps = list(cuts["articulation_points"])

    bridge_checks: List[Tuple[Tuple[str, str], int, bool]] = []
    for u_b, v_b in bridges:
        kept = [e for e in graph.edges if {e.u, e.v} != {u_b, v_b}]
        g_del = TransitGraph.from_records(graph.vertex_order, graph.vertices, kept)
        c_new = len(g_del.weakly_connected_components())
        bridge_checks.append(((u_b, v_b), c_new, c_new > base_comps))

    ap_checks: List[Tuple[str, int, bool]] = []
    for v_cut in aps:
        verts = [v for v in graph.vertex_order if v != v_cut]
        meta = {k: v for k, v in graph.vertices.items() if k != v_cut}
        kept = [e for e in graph.edges if e.u != v_cut and e.v != v_cut]
        g_del = TransitGraph.from_records(verts, meta, kept)
        c_new = len(g_del.weakly_connected_components())
        ap_checks.append((v_cut, c_new, c_new > base_comps))

    bridge_set = {frozenset(b) for b in bridges}
    non_bridge = next((e for e in graph.edges if frozenset({e.u, e.v}) not in bridge_set), None)
    non_bridge_verified = True
    if non_bridge is not None:
        kept_nb = [e for e in graph.edges if e.edge_id != non_bridge.edge_id]
        g_nb = TransitGraph.from_records(graph.vertex_order, graph.vertices, kept_nb)
        non_bridge_verified = len(g_nb.weakly_connected_components()) == base_comps

    return {
        "base_components": base_comps,
        "bridge_checks": bridge_checks,
        "ap_checks": ap_checks,
        "non_bridge_sample_id": non_bridge.edge_id if non_bridge else None,
        "non_bridge_no_split": non_bridge_verified,
    }


def evaluate_interventions(
    base_graph: TransitGraph, od_pairs: List[tuple[str, str]]
) -> List[Dict[str, object]]:
    base_comps = len(base_graph.weakly_connected_components())
    base_reach = count_reachable_pairs(base_graph)
    base_od = {
        (o, d): float(dijkstra_shortest_path(base_graph, o, d)["distances"][d])
        for o, d in od_pairs
    }
    cuts = bridges_and_articulation_points(base_graph)
    bridges = list(cuts["bridges"])
    aps = list(cuts["articulation_points"])

    def drop_bridge(g: TransitGraph) -> TransitGraph:
        if not bridges:
            return g
        u_b, v_b = bridges[0]
        kept = [e for e in g.edges if {e.u, e.v} != {u_b, v_b}]
        return TransitGraph.from_records(g.vertex_order, g.vertices, kept)

    def drop_nonbridge(g: TransitGraph) -> TransitGraph:
        b_sets = {frozenset(b) for b in bridges}
        target = next((e for e in g.edges if frozenset({e.u, e.v}) not in b_sets), g.edges[0])
        kept = [e for e in g.edges if e.edge_id != target.edge_id]
        return TransitGraph.from_records(g.vertex_order, g.vertices, kept)

    def drop_one_direction(g: TransitGraph) -> TransitGraph:
        kept = [e for e in g.edges if not (e.u == "V12" and e.v == "V11")]
        return TransitGraph.from_records(g.vertex_order, g.vertices, kept)

    def double_rail_weight(g: TransitGraph) -> TransitGraph:
        mod_edges = [
            EdgeRecord(
                edge_id=e.edge_id,
                u=e.u,
                v=e.v,
                direction=e.direction,
                mode=e.mode,
                travel_time_min=e.travel_time_min * 2.0 if e.mode == "light_rail" else e.travel_time_min,
                value_type=e.value_type,
                source_id=e.source_id,
                retrieval_date=e.retrieval_date,
                derivation=e.derivation,
            )
            for e in g.edges
        ]
        return TransitGraph.from_records(g.vertex_order, g.vertices, mod_edges)

    def remove_cut_vertex(g: TransitGraph) -> TransitGraph:
        v_del = aps[0] if aps else "V06"
        verts = [v for v in g.vertex_order if v != v_del]
        meta = {k: v for k, v in g.vertices.items() if k != v_del}
        edges = [e for e in g.edges if e.u != v_del and e.v != v_del]
        return TransitGraph.from_records(verts, meta, edges)

    interventions: List[tuple[str, str, Callable[[TransitGraph], TransitGraph]]] = [
        ("I1_bridge_closure", "Bridge edge pair removal", drop_bridge),
        ("I2_noncritical_edge", "Non-bridge edge removal", drop_nonbridge),
        ("I3_directional_arc", "Directional arc removal (V12->V11)", drop_one_direction),
        ("I4_rail_delay_2x", "2x travel time on light_rail", double_rail_weight),
        ("I5_articulation_node", "Articulation point removal", remove_cut_vertex),
    ]

    rows: List[Dict[str, object]] = []
    for iid, desc, fn in interventions:
        mg = fn(copy.deepcopy(base_graph))
        comps = len(mg.weakly_connected_components())
        reach = count_reachable_pairs(mg)
        deltas = {}
        for o, d in od_pairs:
            if o in mg.adj_list and d in mg.adj_list:
                nd = float(dijkstra_shortest_path(mg, o, d)["distances"][d])
            else:
                nd = math.inf
            deltas[f"{o}->{d}"] = round(nd - base_od[(o, d)], 2) if not math.isinf(nd) else "INF"
        rows.append(
            {
                "intervention_id": iid,
                "description": desc,
                "components": comps,
                "delta_components": comps - base_comps,
                "reachable_pairs": reach,
                "newly_unreachable_pairs": max(0, base_reach - reach),
                "od_deltas_min": str(deltas),
            }
        )
    return rows
