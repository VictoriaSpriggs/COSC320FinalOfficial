# Formal Graph Model & Proofs

## 1. Directed Weighted Graph Definition
Let $G = (V, E, w)$ represent the Baltimore transit corridor network, where:
- $V$ is the finite set of transit stops, stations, and designated transfer points ($|V| = 30$).
- $E \subseteq \{(u, v) \in V \times V : u \neq v\}$ is the set of directed travel arcs ($|E| = 98$).
- $w : E \to \mathbb{R}_{\ge 0}$ maps each arc to its scheduled or derived travel time in minutes.
- A `bidirectional` physical link between $u$ and $v$ generates two directed arcs $(u, v)$ and $(v, u)$ in $E$ while counting as **1 physical connection** ($52$ total physical connections).
- Missing arcs in the $n \times n$ adjacency matrix $A$ are represented by $+\infty$, with diagonal entries $A[i, i] = 0$. Parallel arcs between identical endpoints retain distinct service rows in the adjacency list and collapse to $\min w$ in $A$.

## 2. Dijkstra Loop Invariant & Non-Negative Weight Justification
- **Loop Invariant:** At the start of every iteration of the priority-queue loop, for every vertex $x \in S$ (the finalized set), $\text{dist}[x] = \delta(s, x)$ equals the true shortest-path weight from source $s$ to $x$; for every $y \notin S$, $\text{dist}[y]$ equals the minimum weight among all paths from $s$ to $y$ whose intermediate vertices lie strictly inside $S$.
- **Inductive Argument:** Initially $S = \emptyset$, $\text{dist}[s] = 0$, and $\text{dist}[y] = \infty$ for $y \neq s$. When vertex $u \notin S$ with minimum $\text{dist}[u]$ is popped, any alternative path from $s$ to $u$ must exit $S$ through some first unfinalized vertex $y \notin S$. By the inductive hypothesis, the prefix to $y$ has weight at least $\text{dist}[y] \ge \text{dist}[u]$. Because all arc weights satisfy $w(e) \ge 0$, the remaining subpath from $y$ to $u$ has non-negative weight, so $\delta(s, u) = \text{dist}[u]$.
- **Negative-Weight Counterexample:** Let $V = \{A, B, C\}$ with arcs $(A \to B, 5)$, $(A \to C, 2)$, and $(C \to B, -10)$. Starting at $A$, Dijkstra pops $C$ ($\text{dist}[C] = 2$), relaxes $B$ to $-8$ only if $C$ precedes $B$; if $(A \to B, 1)$ and $(A \to C, 2)$, $(C \to B, -5)$, Dijkstra finalizes $B$ at distance $1$ first and misses $A \to C \to B$ of cost $-3$.

## 3. Low-Link Bridge & Articulation Point Conditions
On the simple undirected projection $G_{\text{proj}} = (V, E_{\text{proj}})$, let $\text{disc}[u]$ be the DFS discovery timestamp and $\text{low}[u] = \min(\{\text{disc}[u]\} \cup \{\text{disc}[w] : (u, w) \text{ is a back-edge}\} \cup \{\text{low}[c] : c \text{ is a DFS child of } u\})$.
- **Bridge Condition:** A DFS tree edge $(p, u)$ is a bridge if and only if $\text{low}[u] > \text{disc}[p]$, meaning no vertex in the subtree of $u$ can reach $p$ or any strict ancestor of $p$ without traversing $(p, u)$.
- **Articulation Conditions:** A DFS root $r$ is an articulation point if and only if it has at least two DFS tree children. A non-root vertex $p$ is an articulation point if and only if it has at least one DFS child $u$ satisfying $\text{low}[u] \ge \text{disc}[p]$.
