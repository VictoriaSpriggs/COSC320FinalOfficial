from pathlib import Path

from src.graph import TransitGraph


def test_real_dataset_minima_and_integrity() -> None:
    root = Path(__file__).resolve().parents[1]
    g = TransitGraph.from_csv_files(root / "data" / "vertices.csv", root / "data" / "edges.csv")
    assert len(g.vertex_order) >= 30
    assert g.physical_connection_count() >= 50
    modes = {e.mode for e in g.edges}
    assert len(modes) >= 2
    assert len(g.weakly_connected_components()) == 1
