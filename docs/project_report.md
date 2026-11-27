# Smart Courier Planning & Optimization System
## Academic Project Report

---

## 1. Title Page

**Project Title:** Smart Courier Planning & Optimization System  
**Domain:** Design & Analysis of Algorithms (DAA) / Data Structures & Algorithms (DSA)  
**Technology Stack:** Python 3, Streamlit, Pandas, NumPy, Matplotlib, NetworkX, Pytest  
**Execution Model:** 100% Local & Offline (No External APIs)  
**Date:** November 2026  

---

## 2. Abstract

Last-mile courier operations require simultaneously resolving three intertwined computational problems: prioritizing urgent customer consignments, packing capacity-constrained delivery vehicles for maximum economic value, and routing vehicles efficiently across a road network. This project presents the **Smart Courier Planning & Optimization System**, an integrated Python and Streamlit application that combines four foundational algorithmic paradigms—Divide and Conquer (**Merge Sort**), Dynamic Programming (**0/1 Knapsack**), Greedy Graph Search (**Dijkstra's Shortest Path**), and Approximation Heuristics (**Nearest Neighbor TSP over Dijkstra Metric Closure**)—into a unified, interactive logistics dashboard. Every core algorithm is implemented manually from first principles without delegating algorithmic logic to solver libraries. Empirical benchmarking across varying parcel counts (`10` to `1,000`), knapsack capacities (`25` to `500`), and network sizes (`10` to `200` vertices) validates the theoretical time complexities, while an automated 11-test Pytest suite verifies correctness and boundary handling.

---

## 3. Introduction

Modern e-commerce and urban logistics hubs process hundreds of parcels daily under strict service-level deadlines and finite vehicle payload limits. Dispatchers cannot rely on manual intuition alone: loading parcels naively by earliest deadline can severely under-utilize cargo capacity or sacrifice total delivery value, while visiting stops in arbitrary order wastes fuel and transit time.

This project bridges classical Design and Analysis of Algorithms (DAA) theory with practical logistics engineering by building a modular software system where theoretical algorithms power every stage of real-world dispatch planning and expose transparent visual evidence (sorted tables, full Dynamic Programming matrices, shortest-path trees, and expanded road graphs).

---

## 4. Problem Statement

Given:
1. A set of $n$ parcels, each defined by an ID, customer, destination hub, integer weight $w_i > 0$, priority tier $p_i \in \{1..5\}$, deadline $d_i > 0$ (hours), and delivery value $v_i \ge 0$;
2. A courier vehicle with finite weight capacity $W$;
3. A connected weighted road network $G = (V, E, w)$ containing a central depot and delivery hubs with positive road distances $w(u, v) > 0$;

Design and implement an offline software system that:
- Prioritizes parcels deterministically by urgency and tier;
- Selects an optimal subset of indivisible parcels maximizing total value within capacity $W$;
- Computes exact shortest paths between any two network locations;
- Constructs an efficient closed delivery route visiting all selected parcel destinations and returning to the depot;
- Benchmarks and visualizes empirical algorithm performance.

---

## 5. Objectives

1. Implement **Merge Sort** manually to prioritize parcels in $\mathcal{O}(n \log n)$ time.
2. Implement **0/1 Knapsack Dynamic Programming** manually in $\mathcal{O}(n \times W)$ time with exact DP backtracking.
3. Implement **Dijkstra's Shortest Path** manually using an adjacency list and binary min-heap in $\mathcal{O}((V + E) \log V)$ time.
4. Implement **Nearest Neighbor TSP** over Dijkstra's metric closure, expanding intermediate transit nodes along the physical graph.
5. Build a responsive, multi-page **Streamlit** dashboard with live CRUD operations and custom CSV upload validation.
6. Conduct rigorous multi-trial runtime benchmarking using `time.perf_counter()` and verify correctness with `pytest`.

---

## 6. Existing System and Proposed System

### Existing System (Manual / Siloed Approaches)
- Dispatchers often sort manifests manually in spreadsheets or apply greedy first-fit loading, which fails to achieve optimal value under capacity limits.
- Route planning relies on guesswork or external cloud APIs that require paid keys and constant internet connectivity.
- Existing academic scripts typically demonstrate isolated algorithms in command-line snippets without integrated datasets or visual inspection.

### Proposed System
- **Unified Offline Pipeline:** Integrates sorting, DP optimization, shortest-path graph search, and TSP approximation locally in Python.
- **Stage Decoupling:** Keeps deadline sorting (`Merge Sort`) separate from value maximization (`0/1 Knapsack`), ensuring clarity without compromising mathematical optimality.
- **Interactive Transparency:** Exposes the full `dp[i][w]` table, adjacency list, shortest-path distance table, expanded route legs, and empirical runtime charts in a single clean interface.

---

## 7. Functional Requirements

1. **Parcel Management:** View, add, edit, delete, reset, and upload parcel CSV datasets with strict schema validation.
2. **Prioritization:** Sort parcels via Merge Sort and report pairwise comparison count and runtime.
3. **Capacity Optimization:** Configure vehicle capacity $W$, execute 0/1 Knapsack, view DP table, selected/rejected IDs, and utilization charts.
4. **Shortest Path Query:** Select any source and destination hub to view exact shortest path and distance table from the depot.
5. **Tour Generation:** Compute Nearest Neighbor TSP route across destinations of selected parcels, showing leg distances and expanded physical road sequence.
6. **Benchmarking & Reporting:** Run multi-trial empirical benchmarks, export CSV results, and display runtime comparison plots.

---

## 8. System Architecture

The application uses a four-layer modular architecture:
- **Presentation Layer (`app.py`, `pages/*.py`):** Six Streamlit views sharing state via `st.session_state`.
- **Service Layer (`modules/`):** `ParcelManager`, `GraphManager`, `RouteOptimizer`, and `benchmarking.py`.
- **Algorithm Layer (`algorithms/`):** Pure Python implementations (`merge_sort.py`, `knapsack.py`, `dijkstra.py`, `nearest_neighbor.py`).
- **Utility & Data Layer (`utils/`, `data/`, `performance/`):** CSV validators, Matplotlib/NetworkX visualizers, and benchmark storage.

Detailed diagrams are maintained in `docs/system_architecture.md`.

---

## 9. Data Structures Used

| Data Structure | Where Used | Purpose |
| :--- | :--- | :--- |
| **Python `list` of `dict`** | Merge Sort, Knapsack | Stores parcel records and sub-arrays during divide-and-conquer |
| **2D Matrix (`list[list[int]]`)** | 0/1 Knapsack | Stores $(n+1) \times (W+1)$ DP subproblem solutions |
| **Adjacency List (`dict[str, list[tuple[str, float]]]`)** | Graph Manager, Dijkstra | Compact $\mathcal{O}(V + E)$ representation of weighted road network |
| **Binary Min-Heap (`heapq`)** | Dijkstra | Extracts minimum-distance frontier vertex in $\mathcal{O}(\log V)$ |
| **Hash Map & Set (`dict`, `set`)** | Dijkstra, TSP, Validation | $\mathcal{O}(1)$ visited tracking, predecessors, distance matrix, and duplicate checks |
| **Pandas `DataFrame`** | UI & CSV Loader | Tabular validation, filtering, and dashboard rendering |

---

## 10. Algorithm Explanations

### A. Merge Sort (Parcel Prioritization)
Divides the parcel array recursively into two halves until base size $\le 1$, then merges halves in linear time using a three-tier comparator: earliest `deadline` ascending, highest `priority` descending, and `parcel_id` ascending.

### B. 0/1 Knapsack (Optimal Package Selection)
Evaluates whether each indivisible parcel $i$ should be excluded or included at every integer sub-capacity $w \in [0, W]$ to maximize total delivery value. Once `dp[n][W]` is computed, backtracking traces included items by checking `dp[i][rem_w] != dp[i-1][rem_w]`.

### C. Dijkstra's Algorithm (Shortest Path)
Maintains tentative distances initialized to $\infty$ (and $0$ at source). A min-heap repeatedly extracts the unvisited vertex $u$ with smallest tentative distance and relaxes all outgoing edges $(u, v)$.

### D. Nearest Neighbor TSP (Route Planning)
Computes all-pairs shortest distances and paths among $\{\text{Depot}\} \cup D_{\text{selected}}$ via Dijkstra (metric closure), greedily selects the nearest unvisited destination at each step, returns to the depot, and expands each logical leg into its intermediate physical road nodes. Because TSP is NP-hard, Nearest Neighbor is a fast heuristic and does not guarantee the globally optimal tour.

---

## 11. Pseudocode

### Merge Sort
```text
MERGE-SORT(A):
    if |A| <= 1: return A
    mid <- |A| // 2
    return MERGE(MERGE-SORT(A[:mid]), MERGE-SORT(A[mid:]))
```

### 0/1 Knapsack
```text
KNAPSACK(weights, values, n, W):
    dp <- (n+1) x (W+1) array of 0s
    for i <- 1 to n:
        for w <- 0 to W:
            if weights[i-1] <= w:
                dp[i][w] <- max(dp[i-1][w], values[i-1] + dp[i-1][w - weights[i-1]])
            else:
                dp[i][w] <- dp[i-1][w]
    return dp
```

### Dijkstra
```text
DIJKSTRA(adj, src):
    dist[v] <- INF for all v; dist[src] <- 0
    push (0, src) into min-heap PQ
    while PQ not empty:
        d, u <- pop-min(PQ)
        if u visited: continue
        mark u visited
        for (v, w) in adj[u]:
            if d + w < dist[v]:
                dist[v] <- d + w; pred[v] <- u
                push (dist[v], v) into PQ
```

### Nearest Neighbor TSP
```text
NEAREST-NEIGHBOR-TSP(adj, depot, targets):
    M, P <- ALL-PAIRS-DIJKSTRA(adj, {depot} U targets)
    tour <- [depot]; unvisited <- set(targets); curr <- depot
    while unvisited not empty:
        nxt <- argmin_{v in unvisited} M[curr][v]
        append nxt to tour; remove nxt from unvisited; curr <- nxt
    append depot to tour
    expand each (tour[i], tour[i+1]) using P
```

---

## 12. Mathematical Formulations

1. **Merge Sort Recurrence:**
   $$T(n) = 2T\!\left(\frac{n}{2}\right) + \Theta(n) \implies T(n) = \Theta(n \log n)$$

2. **0/1 Knapsack Integer Linear Program & DP:**
   $$\max \sum_{i=1}^{n} v_i x_i \quad \text{s.t.} \quad \sum_{i=1}^{n} w_i x_i \le W,\; x_i \in \{0,1\}$$
   $$dp[i][w] = \max\big(dp[i-1][w],\; v_i + dp[i-1][w - w_i]\big) \quad (w_i \le w)$$

3. **Dijkstra Edge Relaxation:**
   $$\text{dist}[v] \leftarrow \min\big(\text{dist}[v],\; \text{dist}[u] + w(u, v)\big)$$

4. **TSP Tour Objective (Metric Closure):**
   $$D_{\text{tour}} = \sum_{j=0}^{k-1} M[s_j][s_{j+1}], \quad s_0 = s_k = \text{Depot}$$

---

## 13. Time and Space Complexity

| Algorithm | Best Case | Average Case | Worst Case | Space Complexity |
| :--- | :--- | :--- | :--- | :--- |
| **Merge Sort** | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n)$ |
| **0/1 Knapsack (2D DP)** | $\mathcal{O}(n \times W)$ | $\mathcal{O}(n \times W)$ | $\mathcal{O}(n \times W)$ | $\mathcal{O}(n \times W)$ |
| **Dijkstra (Binary Heap)** | $\mathcal{O}((V+E)\log V)$ | $\mathcal{O}((V+E)\log V)$ | $\mathcal{O}((V+E)\log V)$ | $\mathcal{O}(V + E)$ |
| **Nearest Neighbor TSP** | $\mathcal{O}(k(V+E)\log V + k^2)$ | $\mathcal{O}(k(V+E)\log V + k^2)$ | $\mathcal{O}(k(V+E)\log V + k^2)$ | $\mathcal{O}(V + k^2)$ |

---

## 14. Dataset Description

1. **`data/parcels.csv` (35 records):** Columns `parcel_id`, `customer_name`, `destination`, `weight` (4–18 kg, total 337 kg), `priority` (1–5), `deadline` (2–48 hours), `delivery_value` (190–980).
2. **`data/locations.csv` (14 hubs):** Columns `location_id` (`LOC01`–`LOC14`), `location_name`, `latitude`, `longitude`, with `LOC01` serving as the default `Central Depot (Hub)`.
3. **`data/routes.csv` (30 undirected weighted edges):** Columns `source`, `destination`, `distance` (2.3–17.5 km), forming a single connected graph so every hub is reachable from `LOC01`.

---

## 15. Implementation Details

- **Default Pipeline Result (`W = 80 kg`, `Depot = LOC01`):**
  - Merge Sort sorts all `35` parcels in `140` pairwise comparisons.
  - 0/1 Knapsack selects `11` parcels (`P010, P022, P001, P018, P028, P031, P012, P020, P026, P030, P034`), achieving exact capacity utilization `80 / 80 kg` and maximum delivery value `8,000`.
  - Nearest Neighbor TSP visits all `11` selected destinations in sequence `LOC01 -> LOC06 -> LOC13 -> LOC10 -> LOC08 -> LOC14 -> LOC02 -> LOC11 -> LOC04 -> LOC09 -> LOC12 -> LOC07 -> LOC01` with total distance `96.90 km`, expanding intermediate transit vertices (`LOC08`, `LOC11`, `LOC09`, `LOC03`) into the 17-node physical path.
- **Input Validation (`utils/data_loader.py`):** Rejects empty CSVs, missing columns, duplicate IDs, non-numeric values, negative/zero weights or distances, and out-of-range priorities (`1..5`).

---

## 16. Screenshots

All genuine application screenshots captured from the running Streamlit server (`http://localhost:8501`) are stored in `screenshots/`:

1. **Main Dashboard:** `screenshots/01_dashboard.png`
2. **Parcel Sorting Output (Merge Sort):** `screenshots/02_parcel_sorting.png`
3. **Knapsack DP Table & Selected Parcels:** `screenshots/03_knapsack_dp.png`
4. **Dijkstra Shortest Path (`LOC01 -> LOC04`):** `screenshots/04_dijkstra_shortest_path.png`
5. **Nearest Neighbor TSP Final Route & Graph:** `screenshots/05_tsp_final_route.png`
6. **Runtime Comparison Charts:** `screenshots/06_runtime_comparison_charts.png`
7. **Performance Analysis Table & Complexity:** `screenshots/07_performance_analysis.png`
8. **In-App Documentation:** `screenshots/08_documentation.png`

---

## 17. Test Cases and Results

Executed via `pytest -v` (`11 passed in 0.37s`):

| Test File | Test Case | Status |
| :--- | :--- | :--- |
| `tests/test_data_validation.py` | `test_default_datasets_are_valid` | PASSED |
| `tests/test_data_validation.py` | `test_empty_and_malformed_csv_rejected` | PASSED |
| `tests/test_dijkstra.py` | `test_dijkstra_shortest_path_correctness` | PASSED |
| `tests/test_dijkstra.py` | `test_dijkstra_all_and_unreachable_nodes` | PASSED |
| `tests/test_dijkstra.py` | `test_dijkstra_invalid_inputs` | PASSED |
| `tests/test_knapsack.py` | `test_knapsack_small_optimal_example` | PASSED |
| `tests/test_knapsack.py` | `test_knapsack_capacity_constraint_and_edge_cases` | PASSED |
| `tests/test_sorting.py` | `test_merge_sort_orders_by_deadline_priority_and_id` | PASSED |
| `tests/test_sorting.py` | `test_merge_sort_edge_cases` | PASSED |
| `tests/test_tsp.py` | `test_tsp_route_completeness_return_and_path_expansion` | PASSED |
| `tests/test_tsp.py` | `test_tsp_handles_unreachable_and_empty_destinations` | PASSED |

---

## 18. Runtime Comparison

Actual multi-trial measurements recorded in `performance/benchmark_results.csv` (`5` trials per configuration using `time.perf_counter()`, with synthetic data generation strictly excluded from timed sections):

### Parcel Algorithms (`W = 100` for Knapsack)

| Input Size (`n`) | Merge Sort Avg (ms) | 0/1 Knapsack Avg (ms) |
| :---: | :---: | :---: |
| 10 | 0.0138 | 0.1350 |
| 50 | 0.0970 | 0.3881 |
| 100 | 0.2625 | 0.6789 |
| 500 | 1.1847 | 3.5325 |
| 1000 | 2.6306 | 6.4867 |

### Knapsack Capacity Scaling (`n = 50`)

| Capacity (`W`) | 0/1 Knapsack Avg (ms) |
| :---: | :---: |
| 25 | 0.0976 |
| 50 | 0.1736 |
| 100 | 0.3222 |
| 250 | 0.7701 |
| 500 | 1.7484 |

### Graph Algorithms

| Graph Size (`V, E`) | Dijkstra Avg (ms) | Nearest Neighbor TSP (`k` stops) Avg (ms) |
| :---: | :---: | :---: |
| `V=10, E=22` | 0.0198 | 0.1311 (`k=5`) |
| `V=25, E=65` | 0.0257 | 0.5043 (`k=12`) |
| `V=50, E=150` | 0.0597 | 1.2190 (`k=15`) |
| `V=100, E=350` | 0.1412 | 2.3395 (`k=15`) |
| `V=200, E=800` | 0.3011 | 5.0942 (`k=15`) |

---

## 19. Performance Analysis

1. **Merge Sort vs. 0/1 Knapsack:** Merge Sort grows sub-linearly per item (`~2.63 ms` at `n=1000`), consistently outperforming 0/1 Knapsack (`~6.49 ms` at `n=1000, W=100`), which executes $n \times W = 100,000$ DP cell evaluations.
2. **Pseudo-Polynomial Sensitivity:** Holding $n=50$ fixed and scaling $W$ from `25` to `500` (20× increase) increases Knapsack runtime from `0.0976 ms` to `1.7484 ms` (~17.9×), confirming $\mathcal{O}(n \times W)$ linear dependence on $W$.
3. **Dijkstra vs. Nearest Neighbor TSP:** Single-source Dijkstra completes in `0.3011 ms` even at `V=200, E=800`. Nearest Neighbor TSP takes `5.0942 ms` (~16.9×) at `k=15` stops because computing the metric closure invokes Dijkstra $k + 1$ times before performing the fast $\mathcal{O}(k^2)$ greedy pass.

---

## 20. Limitations

1. **TSP Optimality Gap:** Nearest Neighbor is a greedy heuristic and can produce longer tours than exact solvers (e.g., Held-Karp) or local search improvements (e.g., 2-opt).
2. **Single Vehicle & Static Weights:** Models one vehicle of integer capacity $W$ over static road distances without time-window penalties during route traversal.
3. **DP Memory Footprint:** Storing the full $(n+1) \times (W+1)$ table for backtracking consumes $\mathcal{O}(nW)$ memory if $W$ is extremely large.

---

## 21. Future Scope

1. Integrate **2-opt / 3-opt local search** after Nearest Neighbor initialization to reduce tour distance.
2. Extend to **Multi-Vehicle Capacitated Routing (CVRP)** and **Time-Window Constraints (VRPTW)**.
3. Add **A\*** heuristic search using Haversine geographic coordinates from `locations.csv`.
4. Support GCD weight compression or branch-and-bound for high-precision fractional/large-capacity Knapsack inputs.

---

## 22. Conclusion

The **Smart Courier Planning & Optimization System** successfully unites four classical algorithms into a complete, locally executable software product. Through rigorous manual implementation, strict dataset validation, automated unit testing (`11/11` passing), empirical runtime benchmarking, and a clean Streamlit interface, the system demonstrates both theoretical algorithmic soundness and practical engineering utility.

---

## 23. References

1. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. *Introduction to Algorithms* (4th ed.). MIT Press.
2. Kleinberg, J., & Tardos, É. *Algorithm Design*. Pearson.
3. Dijkstra, E. W. (1959). "A note on two problems in connexion with graphs." *Numerische Mathematik*, 1, 269–271.
4. Applegate, D. L., Bixby, R. E., Chvátal, V., & Cook, W. J. *The Traveling Salesman Problem: A Computational Study*. Princeton University Press.
5. Streamlit Documentation: https://docs.streamlit.io/
