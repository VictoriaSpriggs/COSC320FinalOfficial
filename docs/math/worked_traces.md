# Worked Synthetic Trace (6-Vertex Graph)

Consider synthetic graph $G_{\text{syn}}$ with vertices $V = \{1, 2, 3, 4, 5, 6\}$ and arcs $(1,2,4), (1,3,2), (3,2,1), (2,4,5), (3,5,10), (4,5,2), (5,6,3)$.

## 1. Priority-Queue Dijkstra Trace from Source `1`
| Step | Popped `(dist, u)` | Finalized Set $S$ | Updated Distances `dist[1..6]` |
| :--- | :--- | :--- | :--- |
| Init | — | $\emptyset$ | `{1: 0, 2: ∞, 3: ∞, 4: ∞, 5: ∞, 6: ∞}` |
| 1 | `(0, 1)` | `{1}` | `{1: 0, 2: 4, 3: 2, 4: ∞, 5: ∞, 6: ∞}` |
| 2 | `(2, 3)` | `{1, 3}` | `{1: 0, 2: 3, 3: 2, 4: ∞, 5: 12, 6: ∞}` |
| 3 | `(3, 2)` | `{1, 3, 2}` | `{1: 0, 2: 3, 3: 2, 4: 8, 5: 12, 6: ∞}` |
| 4 | `(8, 4)` | `{1, 3, 2, 4}` | `{1: 0, 2: 3, 3: 2, 4: 8, 5: 10, 6: ∞}` |
| 5 | `(10, 5)` | `{1, 3, 2, 4, 5}` | `{1: 0, 2: 3, 3: 2, 4: 8, 5: 10, 6: 13}` |
| 6 | `(13, 6)` | `{1, 3, 2, 4, 5, 6}` | `{1: 0, 2: 3, 3: 2, 4: 8, 5: 10, 6: 13}` |

## 2. Iterative Low-Link DFS Trace (Undirected Projection)
| Vertex $u$ | Parent $p$ | `disc[u]` | `low[u]` | Cut Classification |
| :--- | :--- | :--- | :--- | :--- |
| `1` | `None` | 1 | 1 | Root with 1 DFS child (not articulation point) |
| `2` | `1` | 2 | 1 | Back-edge `(3, 1)` lowers ancestor chain to 1 |
| `3` | `2` | 3 | 1 | Back-edge to `1` sets `low[3] = 1` |
| `4` | `2` | 4 | 1 | Cycle `2-3-5-4-2` lowers `low[4]` to 1 |
| `5` | `4` | 5 | 1 | Non-root with child `6` where `low[6] = 6 >= disc[5] = 5` -> **Articulation Point** |
| `6` | `5` | 6 | 6 | Tree edge `(5, 6)` has `low[6] = 6 > disc[5] = 5` -> **Bridge `(5, 6)`** |
