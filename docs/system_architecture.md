# System Architecture

## 1. Architectural Overview

The **Smart Courier Planning & Optimization System** follows a clean, four-layer modular architecture separating core algorithms, domain services, presentation pages, and data/benchmarking utilities:

```mermaid
flowchart TD
    UI["Streamlit Presentation Layer (app.py + pages/)"]
    SVC["Domain Service Layer (modules/)"]
    ALG["Core Algorithms Layer (algorithms/)"]
    UTL["Utilities & Data Layer (utils/, data/, performance/)"]

    UI --> SVC
    UI --> UTL
    SVC --> ALG
    SVC --> UTL
```

---

## 2. Three-Stage Algorithmic Pipeline

```mermaid
flowchart LR
    CSV["parcels.csv / Uploaded CSV"] --> VAL["Data Loader & Validator"]
    VAL --> S1["Stage 1: Merge Sort (O(n log n))"]
    S1 --> S2["Stage 2: 0/1 Knapsack DP (O(n x W))"]
    LOC["locations.csv + routes.csv"] --> GM["Graph Manager (Adjacency List)"]
    S2 --> S3["Stage 3: Dijkstra Metric Closure + Nearest Neighbor TSP"]
    GM --> S3
    S3 --> OUT["KPI Dashboard, Expanded Tour & Network Plots"]
```

### Why Stages 1 and 2 Are Decoupled
- **Stage 1 (Merge Sort)** orders parcels for dispatcher clarity (`deadline` asc, `priority` desc, `parcel_id` asc).
- **Stage 2 (0/1 Knapsack)** solves the global combinatorial capacity optimization over the parcel set regardless of input order, ensuring a greedy deadline-first load does not waste vehicle capacity or lose higher total delivery value.

---

## 3. Component Responsibilities

| Layer | File | Responsibility |
| :--- | :--- | :--- |
| **Core Algorithms** | `algorithms/merge_sort.py` | Manual recursive Merge Sort and comparison counter |
| | `algorithms/knapsack.py` | 2D bottom-up DP solver + backtracking reconstruction |
| | `algorithms/dijkstra.py` | Min-heap Dijkstra + all-pairs metric closure |
| | `algorithms/nearest_neighbor.py` | Greedy TSP heuristic + intermediate node path expansion |
| **Domain Modules** | `modules/parcel_manager.py` | Add, update, delete, and sort parcel records |
| | `modules/graph_manager.py` | Build adjacency list and run shortest-path queries |
| | `modules/route_optimizer.py` | Coordinate the 3-stage pipeline end-to-end |
| | `modules/benchmarking.py` | Multi-trial `time.perf_counter()` empirical benchmarking |
| **Utilities** | `utils/data_loader.py` | Strict CSV schema, type, and range validation |
| | `utils/visualization.py` | Matplotlib capacity, network, and runtime charts |
| | `utils/helpers.py` | Color palette constants and duration formatting |
| **UI Pages** | `app.py` + `pages/*.py` | Six interactive Streamlit views with shared session state |
