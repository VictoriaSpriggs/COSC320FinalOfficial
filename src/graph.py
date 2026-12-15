from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple


@dataclass(frozen=True)
class EdgeRecord:
    edge_id: str
    u: str
    v: str
    direction: str
    mode: str
    travel_time_min: float
    value_type: str
    source_id: str
    retrieval_date: str
    derivation: str


@dataclass
class TransitGraph:
    vertices: Dict[str, Dict[str, str]]
    edges: List[EdgeRecord]
    adj_list: Dict[str, List[Tuple[str, float, str, str]]]
    adj_matrix: List[List[float]]
    vertex_order: List[str]
    index_of: Dict[str, int]
    missing_sentinel: float = math.inf

    @classmethod
    def from_csv_files(cls, vertices_path: str | Path, edges_path: str | Path) -> "TransitGraph":
        vertices: Dict[str, Dict[str, str]] = {}
        with open(vertices_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames or not {"vertex_id"}.issubset(set(reader.fieldnames)):
                raise ValueError("vertices.csv missing required 'vertex_id' column.")
            for row in reader:
                if row is None or not row.get("vertex_id"):
                    raise ValueError("Empty or malformed vertex row encountered.")
                vid = row["vertex_id"].strip()
                if not vid:
                    raise ValueError("Blank vertex_id encountered.")
                if vid in vertices:
                    raise ValueError(f"Duplicate vertex_id: {vid}")
                vertices[vid] = {k: (v.strip() if isinstance(v, str) else "") for k, v in row.items()}

        edges: List[EdgeRecord] = []
        required_edge_cols = {"edge_id", "u", "v", "direction", "mode", "travel_time_min"}
        with open(edges_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames or not required_edge_cols.issubset(set(reader.fieldnames)):
                raise ValueError("edges.csv missing required columns.")
            for row in reader:
                if row is None or any(row.get(col) is None for col in required_edge_cols):
                    raise ValueError("Malformed edge row encountered.")
                eid = row["edge_id"].strip()
                u = row["u"].strip()
                v = row["v"].strip()
                direction = row["direction"].strip().lower()
                mode = row["mode"].strip()
                raw_w = row["travel_time_min"].strip()
                if not eid or not u or not v or not mode or not raw_w:
                    raise ValueError(f"Missing required field on edge {eid or '<unknown>'}")
                try:
                    w = float(raw_w)
                except ValueError as exc:
                    raise ValueError(f"Non-numeric travel_time_min '{raw_w}' on edge {eid}") from exc
                if math.isnan(w) or math.isinf(w) or w < 0:
                    raise ValueError(f"Invalid weight {w} on edge {eid}")
                if u not in vertices or v not in vertices:
                    raise ValueError(f"Dangling endpoint on edge {eid}: ({u}, {v})")
                if u == v:
                    raise ValueError(f"Self-loop not allowed on edge {eid}: ({u}, {v})")
                if direction not in {"one-way", "bidirectional"}:
                    raise ValueError(f"Invalid direction '{direction}' on edge {eid}")
                edges.append(
                    EdgeRecord(
                        edge_id=eid,
                        u=u,
                        v=v,
                        direction=direction,
                        mode=mode,
                        travel_time_min=w,
                        value_type=(row.get("value_type") or "assumed").strip(),
                        source_id=(row.get("source_id") or "UNSPECIFIED").strip(),
                        retrieval_date=(row.get("retrieval_date") or "").strip(),
                        derivation=(row.get("derivation") or "").strip(),
                    )
                )

        return cls.from_records(vertices.keys(), vertices, edges)

    @classmethod
    def from_records(
        cls,
        vertex_ids: Iterable[str],
        vertices_meta: Optional[Dict[str, Dict[str, str]]] = None,
        edges: Optional[Iterable[EdgeRecord]] = None,
    ) -> "TransitGraph":
        order = sorted(set(vertex_ids))
        idx_map = {vid: i for i, vid in enumerate(order)}
        meta = vertices_meta or {vid: {"vertex_id": vid} for vid in order}
        edge_list = list(edges or [])

        adj_list: Dict[str, List[Tuple[str, float, str, str]]] = {vid: [] for vid in order}
        n = len(order)
        adj_matrix: List[List[float]] = [[math.inf] * n for _ in range(n)]
        for i in range(n):
            adj_matrix[i][i] = 0.0

        def add_arc(src: str, dst: str, weight: float, mode: str, eid: str) -> None:
            if src not in idx_map or dst not in idx_map:
                raise ValueError(f"Arc endpoint outside vertex set: ({src} -> {dst})")
            if weight < 0:
                raise ValueError(f"Negative weight not allowed: {weight}")
            adj_list[src].append((dst, weight, mode, eid))
            i, j = idx_map[src], idx_map[dst]
            if weight < adj_matrix[i][j]:
                adj_matrix[i][j] = weight

        for e in edge_list:
            add_arc(e.u, e.v, e.travel_time_min, e.mode, e.edge_id)
            if e.direction == "bidirectional":
                add_arc(e.v, e.u, e.travel_time_min, e.mode, e.edge_id)

        for vid in order:
            adj_list[vid].sort(key=lambda item: (item[0], item[3], item[1]))

        return cls(
            vertices=meta,
            edges=edge_list,
            adj_list=adj_list,
            adj_matrix=adj_matrix,
            vertex_order=order,
            index_of=idx_map,
        )

    def physical_connection_count(self) -> int:
        pairs: Set[Tuple[str, str]] = set()
        for e in self.edges:
            a, b = sorted((e.u, e.v))
            pairs.add((a, b))
        return len(pairs)

    def directed_arc_count(self) -> int:
        return sum(len(nbrs) for nbrs in self.adj_list.values())

    def density(self) -> float:
        n = len(self.vertex_order)
        if n <= 1:
            return 0.0
        return self.directed_arc_count() / (n * (n - 1))

    def storage_comparison(self) -> Dict[str, float | int]:
        v = len(self.vertex_order)
        arcs = self.directed_arc_count()
        return {
            "V": v,
            "physical_connections": self.physical_connection_count(),
            "directed_arcs": arcs,
            "adj_list_entries": v + arcs,
            "adj_matrix_cells": v * v,
            "density": round(self.density(), 6),
        }

    def undirected_projection(self) -> Dict[str, List[str]]:
        proj: Dict[str, Set[str]] = {vid: set() for vid in self.vertex_order}
        for e in self.edges:
            if e.u != e.v:
                proj[e.u].add(e.v)
                proj[e.v].add(e.u)
        return {vid: sorted(nbrs) for vid, nbrs in proj.items()}

    def weakly_connected_components(self) -> List[List[str]]:
        proj = self.undirected_projection()
        visited: Set[str] = set()
        comps: List[List[str]] = []
        for start in self.vertex_order:
            if start in visited:
                continue
            comp: List[str] = []
            stack = [start]
            visited.add(start)
            while stack:
                curr = stack.pop()
                comp.append(curr)
                for nxt in reversed(proj[curr]):
                    if nxt not in visited:
                        visited.add(nxt)
                        stack.append(nxt)
            comps.append(sorted(comp))
        return comps
