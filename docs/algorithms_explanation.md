# Algorithms Explanation & Complexity Analysis

This document details the four core algorithms manually implemented inside `algorithms/`.

---

## 1. Parcel Prioritization — Manual Merge Sort (`algorithms/merge_sort.py`)

### Purpose
Orders incoming courier parcels so dispatchers see the most urgent and highest-tier consignments first, while maintaining deterministic tie-breaking.

### Comparison Criterion
Given two parcels $a$ and $b$, $a$ precedes $b$ iff:
1. $a.\text{deadline} < b.\text{deadline}$ (earliest deadline first)
2. If deadlines tie, $a.\text{priority} > b.\text{priority}$ (highest priority tier first, where 5 = Critical)
3. If both tie, $a.\text{parcel\_id} \le b.\text{parcel\_id}$ (lexicographical stability)

### Pseudocode
```text
MERGE-SORT(A):
    if length(A) <= 1:
        return A
    mid <- floor(length(A) / 2)
    L <- MERGE-SORT(A[0 : mid])
    R <- MERGE-SORT(A[mid : end])
    return MERGE(L, R)

MERGE(L, R):
    result <- []
    i <- 0, j <- 0
    while i < length(L) and j < length(R):
        if SHOULD-COME-FIRST(L[i], R[j]):
            append L[i] to result; i <- i + 1
        else:
            append R[j] to result; j <- j + 1
    append remaining items from L and R to result
    return result
```

### Complexity
- **Time Complexity:** $T(n) = 2T(n/2) + \Theta(n) = \Theta(n \log n)$ in best, average, and worst cases.
- **Space Complexity:** $\Theta(n)$ auxiliary memory for split/merged lists plus $\mathcal{O}(\log n)$ recursion stack.

---

## 2. Optimal Package Selection — 0/1 Knapsack DP (`algorithms/knapsack.py`)

### Purpose
Selects the optimal subset of indivisible parcels maximizing total delivery value without exceeding vehicle weight capacity $W$. Kept strictly separate from Merge Sort so priority order never compromises global value optimality under weight constraints.

### Mathematical Formulation
$$\max \sum_{i=1}^{n} v_i x_i \quad \text{subject to} \quad \sum_{i=1}^{n} w_i x_i \le W,\quad x_i \in \{0, 1\}$$

### Dynamic Programming Recurrence
$$dp[i][w] = \begin{cases} 0 & \text{if } i = 0 \text{ or } w = 0 \\ dp[i-1][w] & \text{if } w_i > w \\ \max\big(dp[i-1][w],\; v_i + dp[i-1][w - w_i]\big) & \text{if } w_i \le w \end{cases}$$

### Backtracking Reconstruction
Starting at $i = n, r = W$:
- If $dp[i][r] \neq dp[i-1][r]$, item $i$ was selected; record item $i$ and set $r \leftarrow r - w_i$.
- Decrement $i \leftarrow i - 1$ until $i = 0$.

### Complexity
- **Time Complexity:** $\mathcal{O}(n \times W)$ (pseudo-polynomial).
- **Space Complexity:** $\mathcal{O}(n \times W)$ to preserve the full 2D table for exact parcel reconstruction and UI inspection.

---

## 3. Shortest Path — Dijkstra's Algorithm (`algorithms/dijkstra.py`)

### Purpose
Finds exact minimum-distance paths across the weighted delivery road network $G = (V, E, w)$ with $w(u, v) > 0$, represented as an adjacency list `dict[str, list[tuple[str, float]]]`.

### Pseudocode
```text
DIJKSTRA(G, source):
    for each vertex v in V:
        dist[v] <- INF
        pred[v] <- NULL
    dist[source] <- 0
    PQ <- MinHeap([(0, source)])
    visited <- {}

    while PQ is not empty:
        (d, u) <- POP-MIN(PQ)
        if u in visited: continue
        add u to visited
        for each (v, weight) in G[u]:
            if v not in visited and d + weight < dist[v]:
                dist[v] <- d + weight
                pred[v] <- u
                PUSH(PQ, (dist[v], v))
    return dist, pred
```

### Complexity
- **Time Complexity:** $\mathcal{O}((V + E) \log V)$ using a binary min-heap (`heapq`).
- **Space Complexity:** $\mathcal{O}(V + E)$ for the adjacency list, distance map, predecessor map, and heap.

---

## 4. Multi-Stop Routing — Nearest Neighbor TSP over Metric Closure (`algorithms/nearest_neighbor.py`)

### Purpose
Generates a complete closed courier tour starting at the depot, visiting every distinct destination of the Knapsack-selected parcels, and returning to the depot.

### Two-Step Metric Closure Design
1. **Metric Closure (`compute_distance_matrix`):** Run Dijkstra from every stop $s \in \{\text{Depot}\} \cup D_{\text{selected}}$ to obtain exact shortest-path distances $M[u][v]$ and physical node paths $P[u][v]$.
2. **Greedy Tour Construction:** Start at `current = Depot`. Repeatedly pick the unvisited stop $v^* = \arg\min_{v \in U} M[\text{current}][v]$ (with lexicographical tie-breaking), append it to the tour, and finally append `Depot`.
3. **Physical Path Expansion:** Concatenate each leg's Dijkstra shortest path $P[u][v]$ so intermediate transit intersections appear in `full_expanded_route`.

### Approximation Caveat & Complexity
- Nearest Neighbor is a greedy heuristic (`O(k²)` over $k$ stops) and **does not guarantee** the globally optimal TSP tour (TSP is NP-hard).
- **Combined Complexity:** $\mathcal{O}\big(k (V + E) \log V + k^2\big)$.
