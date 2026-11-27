# Smart Courier Planning & Optimization System

An integrated Design & Analysis of Algorithms (DAA) and Data Structures & Algorithms (DSA) logistics planning platform built with Python and Streamlit. The system solves parcel prioritization, optimal vehicle loading, shortest-path routing, and multi-stop tour planning offline without external APIs.

---

## Key Features

- **Parcel Management & Prioritization (`O(n log n)`):** Full CRUD management, custom CSV uploads with validation, and a manual **Merge Sort** implementation ordering parcels by earliest deadline, highest priority, and parcel ID.
- **Optimal Package Selection (`O(n × W)`):** Manual bottom-up **0/1 Knapsack Dynamic Programming** with full DP table inspection, backtracking reconstruction, selected/rejected parcel separation, and capacity utilization charts.
- **Shortest Path Network Analysis (`O((V + E) log V)`):** Adjacency-list weighted road network with a manual **Dijkstra's algorithm** implementation using a binary min-heap (`heapq`).
- **Multi-Stop Dispatch Routing (`O(k(V + E) log V + k²)`):** **Nearest Neighbor TSP** approximation operating over Dijkstra's shortest-path metric closure, automatically expanding every route leg into its physical intermediate road nodes.
- **Empirical Benchmarking Suite:** Multi-trial `time.perf_counter()` benchmarks across parcel counts (`10`–`1000`), knapsack capacities (`25`–`500`), and graph sizes (`V=10..200`, `E=22..800`), exporting CSV logs and Matplotlib runtime charts.
- **Interactive Dashboard:** 6-page corporate logistics dashboard styled in dark navy, crisp white, and teal.

---

## Technology Stack

- **Language:** Python 3.10+ (tested on Python 3.13.7)
- **Web Dashboard:** Streamlit (`>= 1.32.0`)
- **Data Management:** Pandas, CSV
- **Numerical Computation:** NumPy
- **Visualization:** Matplotlib, NetworkX (graph layout & rendering only; Dijkstra is implemented manually)
- **Testing:** Pytest

---

## Project Folder Structure

```text
Courier-Optimization-System/
├── app.py                              # Main Streamlit entry point & sidebar navigation
├── requirements.txt                    # Python dependencies
├── README.md                           # Project guide & quickstart
├── .gitignore                          # Git exclusion rules
├── .streamlit/
│   └── config.toml                     # Light-input / teal-accent theme & nav config
│
├── algorithms/                         # Manual core algorithm implementations
│   ├── __init__.py
│   ├── merge_sort.py                   # Manual recursive Merge Sort
│   ├── knapsack.py                     # 2D DP 0/1 Knapsack + reconstruction
│   ├── dijkstra.py                     # Min-heap Dijkstra + metric closure
│   └── nearest_neighbor.py             # Nearest Neighbor TSP + path expansion
│
├── modules/                            # Domain & orchestration services
│   ├── __init__.py
│   ├── parcel_manager.py               # Parcel CRUD & sorting integration
│   ├── graph_manager.py                # Adjacency list construction & path queries
│   ├── route_optimizer.py              # 3-stage pipeline coordinator
│   └── benchmarking.py                 # Empirical perf_counter benchmarking
│
├── data/                               # Realistic offline sample datasets
│   ├── parcels.csv                     # 35 parcels (weights, priorities, deadlines, values)
│   ├── locations.csv                   # 14 geo-located delivery hubs + depot (LOC01)
│   └── routes.csv                      # 30 weighted connected road edges
│
├── pages/                              # 6 Streamlit dashboard pages
│   ├── __init__.py
│   ├── dashboard.py                    # Executive KPIs & pipeline overview
│   ├── parcel_management.py            # CRUD, CSV upload & Merge Sort output
│   ├── package_optimization.py         # 0/1 Knapsack DP table & capacity charts
│   ├── route_planning.py               # Dijkstra queries, TSP tour & graph view
│   ├── performance_analysis.py         # Live benchmarks & runtime comparison charts
│   └── documentation.py                # In-app formulas & complexity guide
│
├── utils/                              # Shared utilities
│   ├── __init__.py
│   ├── data_loader.py                  # Strict CSV schema & domain validation
│   ├── visualization.py                # Matplotlib/NetworkX charts
│   └── helpers.py                      # Palette constants & formatting helpers
│
├── tests/                              # Automated pytest suite
│   ├── __init__.py
│   ├── test_sorting.py
│   ├── test_knapsack.py
│   ├── test_dijkstra.py
│   ├── test_tsp.py
│   └── test_data_validation.py
│
├── performance/                        # Generated empirical benchmark artifacts
│   ├── benchmark_results.csv
│   └── runtime_charts/
│       ├── parcel_algorithms_runtime.png
│       ├── graph_algorithms_runtime.png
│       └── knapsack_capacity_scaling.png
│
├── screenshots/                        # Verified live application screenshots
│   ├── 01_dashboard.png
│   ├── 02_parcel_sorting.png
│   ├── 03_knapsack_dp.png
│   ├── 04_dijkstra_shortest_path.png
│   ├── 05_tsp_final_route.png
│   ├── 06_runtime_comparison_charts.png
│   ├── 07_performance_analysis.png
│   └── 08_documentation.png
│
└── docs/                               # Formal academic documentation
    ├── project_report.md
    ├── algorithms_explanation.md
    └── system_architecture.md
```

---

## Installation & How to Run

### 1. Create and Activate a Virtual Environment

```bash
cd Courier-Optimization-System
python3 -m venv .venv
source .venv/bin/activate        # On Windows: .venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the Automated Test Suite

```bash
pytest -v
```

### 4. Launch the Streamlit Application

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser. No authentication or internet connection is required.

---

## Algorithm Summary

1. **Merge Sort (`algorithms/merge_sort.py`):** Recursively splits the parcel list and merges sorted halves using explicit multi-key comparisons: `deadline` ascending → `priority` descending → `parcel_id` ascending. Runs in guaranteed `O(n log n)` time.
2. **0/1 Knapsack (`algorithms/knapsack.py`):** Evaluates a `(n + 1) × (W + 1)` DP table to select indivisible parcels maximizing delivery value within capacity `W` in `O(n × W)` time, completely decoupled from sorting order.
3. **Dijkstra's Algorithm (`algorithms/dijkstra.py`):** Computes exact shortest paths from the depot (or between any two hubs) over an adjacency list using `heapq` in `O((V + E) log V)` time.
4. **Nearest Neighbor TSP (`algorithms/nearest_neighbor.py`):** Builds the metric closure over selected stops using Dijkstra, greedily visits the closest unvisited stop in `O(k²)` time, returns to the depot, and expands every leg into physical graph edges.

---

## Application Screenshots

| View | Preview |
| :--- | :--- |
| **Executive Dashboard** | ![Dashboard](screenshots/01_dashboard.png) |
| **Parcel Management & Merge Sort** | ![Parcel Sorting](screenshots/02_parcel_sorting.png) |
| **0/1 Knapsack DP Table & Selection** | ![Knapsack DP](screenshots/03_knapsack_dp.png) |
| **Dijkstra Shortest Path** | ![Dijkstra](screenshots/04_dijkstra_shortest_path.png) |
| **Nearest Neighbor TSP Tour** | ![TSP Route](screenshots/05_tsp_final_route.png) |
| **Runtime Comparison Charts** | ![Runtime Charts](screenshots/06_runtime_comparison_charts.png) |

---

## Uploading to GitHub

```bash
cd Courier-Optimization-System
git init
git add .
git commit -m "Initial commit: Smart Courier Planning & Optimization System"
git branch -M main
git remote add origin https://github.com/<your-username>/Courier-Optimization-System.git
git push -u origin main
```
