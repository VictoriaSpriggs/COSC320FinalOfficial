from __future__ import annotations

import copy
from pathlib import Path
import matplotlib.pyplot as plt
import streamlit as st

from src.bfs_dfs import bfs_traversal, dfs_traversal
from src.bridges import bridges_and_articulation_points
from src.constrained import max_transfer_shortest_path
from src.dijkstra import dijkstra_shortest_path
from src.graph import EdgeRecord, TransitGraph


def render_network_figure(
    graph: TransitGraph,
    highlighted_path: list[str],
    bridges: list[tuple[str, str]],
    aps: list[str],
) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(8, 5))
    coords: dict[str, tuple[float, float]] = {}
    for idx, vid in enumerate(graph.vertex_order):
        meta = graph.vertices.get(vid, {})
        try:
            lon = float(meta.get("lon", ""))
            lat = float(meta.get("lat", ""))
            coords[vid] = (lon, lat)
        except ValueError:
            coords[vid] = (float(idx), float(idx % 5))

    bridge_sets = {frozenset(b) for b in bridges}
    path_pairs = {(highlighted_path[i], highlighted_path[i + 1]) for i in range(len(highlighted_path) - 1)}

    for e in graph.edges:
        if e.u not in coords or e.v not in coords:
            continue
        x1, y1 = coords[e.u]
        x2, y2 = coords[e.v]
        is_bridge = frozenset({e.u, e.v}) in bridge_sets
        is_path = (e.u, e.v) in path_pairs or (e.direction == "bidirectional" and (e.v, e.u) in path_pairs)

        color = "#d62728" if is_bridge else ("#1f77b4" if e.mode == "light_rail" else "#2ca02c")
        lw = 2.8 if (is_path or is_bridge) else 1.2
        linestyle = "-" if e.mode == "light_rail" else "--"
        ax.plot([x1, x2], [y1, y2], color=color, linewidth=lw, linestyle=linestyle, alpha=0.85, zorder=1)

        mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        ax.text(mx, my, f"{e.travel_time_min:g}", fontsize=7, color="#333333", zorder=3)

    ap_set = set(aps)
    for vid in graph.vertex_order:
        if vid not in coords:
            continue
        x, y = coords[vid]
        is_ap = vid in ap_set
        is_on_path = vid in highlighted_path
        node_color = "#ff7f0e" if is_ap else ("#9467bd" if is_on_path else "#1f77b4")
        size = 120 if is_ap else 70
        ax.scatter([x], [y], s=size, color=node_color, edgecolors="black", linewidth=0.8, zorder=4)
        ax.text(x, y, f" {vid}", fontsize=8, fontweight="bold" if is_ap else "normal", zorder=5)

    ax.set_title("Transit Network (Solid=Light Rail, Dashed=Bus, Red=Bridge, Orange=Articulation Pt)")
    ax.set_xlabel("Longitude / X")
    ax.set_ylabel("Latitude / Y")
    fig.tight_layout()
    return fig


def main() -> None:
    st.set_page_config(page_title="Baltimore Transit Network Explorer", layout="wide")
    st.title("Baltimore Transportation Network Analysis (COSC 320)")

    root = Path(__file__).resolve().parents[1]
    base_g = TransitGraph.from_csv_files(root / "data" / "vertices.csv", root / "data" / "edges.csv")

    if "edges_override" not in st.session_state:
        st.session_state.edges_override = copy.deepcopy(base_g.edges)
    if "removed_vertices" not in st.session_state:
        st.session_state.removed_vertices = []

    st.sidebar.header("Graph Modifications (In-Memory Only)")
    rem_v = st.sidebar.multiselect(
        "Remove vertices", options=base_g.vertex_order, default=st.session_state.removed_vertices
    )
    st.session_state.removed_vertices = rem_v

    edge_ids = [e.edge_id for e in base_g.edges]
    selected_eid = st.sidebar.selectbox("Select edge to modify", options=edge_ids)
    curr_edge = next(e for e in st.session_state.edges_override if e.edge_id == selected_eid)
    new_w = st.sidebar.number_input(
        "Travel time (min)", min_value=0.0, value=float(curr_edge.travel_time_min), step=0.5
    )
    drop_selected = st.sidebar.checkbox("Remove selected edge", value=False)

    updated_edges = []
    for e in st.session_state.edges_override:
        if e.u in rem_v or e.v in rem_v:
            continue
        if e.edge_id == selected_eid:
            if drop_selected:
                continue
            updated_edges.append(
                EdgeRecord(
                    e.edge_id,
                    e.u,
                    e.v,
                    e.direction,
                    e.mode,
                    float(new_w),
                    e.value_type,
                    e.source_id,
                    e.retrieval_date,
                    e.derivation,
                )
            )
        else:
            updated_edges.append(e)

    active_verts = [v for v in base_g.vertex_order if v not in rem_v]
    active_meta = {k: v for k, v in base_g.vertices.items() if k in active_verts}
    g = TransitGraph.from_records(active_verts, active_meta, updated_edges)

    st.subheader("Graph Summary & Structural Cuts")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Vertices |V|", len(g.vertex_order))
    c2.metric("Physical Links", g.physical_connection_count())
    c3.metric("Directed Arcs", g.directed_arc_count())
    c4.metric("Density", f"{g.density():.4f}")

    cuts = bridges_and_articulation_points(g)
    bridges = list(cuts["bridges"])
    aps = list(cuts["articulation_points"])
    st.write("**Bridges:**", bridges, "| **Articulation Points:**", aps)

    active_path: list[str] = []
    if len(g.vertex_order) >= 2:
        st.subheader("Routing, Traversals & Max-Transfer Constrained Path")
        col_o, col_d, col_t = st.columns(3)
        origin = col_o.selectbox("Origin", g.vertex_order, index=0)
        dest = col_d.selectbox("Destination", g.vertex_order, index=min(1, len(g.vertex_order) - 1))
        max_x = col_t.number_input("Max transfers", min_value=0, max_value=10, value=1, step=1)

        d_res = dijkstra_shortest_path(g, origin, dest)
        active_path = list(d_res["paths"][dest])
        st.write(
            "**Dijkstra Shortest Path:**",
            " -> ".join(active_path) if active_path else "No path",
            f"({d_res['distances'][dest]} min)",
        )

        c_res = max_transfer_shortest_path(g, origin, dest, int(max_x))
        st.write(
            "**Max-Transfer Route:**",
            " -> ".join(c_res["path"]) if c_res["feasible"] else "Infeasible",
            f"({c_res['total_time']} min, transfers={c_res['transfers_used']})",
        )

        st.write("**BFS Order:**", " -> ".join(bfs_traversal(g, origin)["order"]))
        st.write("**DFS Order:**", " -> ".join(dfs_traversal(g, origin)["order"]))

    st.subheader("Network Visualization")
    fig = render_network_figure(g, active_path, bridges, aps)
    st.pyplot(fig)
    plt.close(fig)

    st.subheader("Active Edges Table")
    st.dataframe([e.__dict__ for e in g.edges], use_container_width=True)


if __name__ == "__main__":
    main()
