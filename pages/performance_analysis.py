"""Page 5: Empirical Performance Analysis & Runtime Benchmarking."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from modules.benchmarking import run_benchmarks
from modules.graph_manager import GraphManager
from modules.route_optimizer import RouteOptimizer
from utils.helpers import get_project_root


def render(graph_manager: GraphManager, optimizer: RouteOptimizer) -> None:
    """Render Performance Analysis page with live benchmarking and charts."""
    st.markdown(
        """
        <div class="page-header">
            <h1>Algorithm Performance Analysis & Empirical Benchmarks</h1>
            <p>Measure actual execution times with <code>time.perf_counter()</code> across increasing parcel counts, knapsack capacities, and graph sizes.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    root = get_project_root()
    perf_csv = root / "performance" / "benchmark_results.csv"
    charts_dir = root / "performance" / "runtime_charts"

    ctrl1, ctrl2 = st.columns([1.2, 2.0])
    with ctrl1:
        trials = st.slider("Averaging Trials per Input Size", min_value=1, max_value=10, value=5)
    with ctrl2:
        st.markdown("<br>", unsafe_allow_html=True)
        run_live = st.button("Run Live Benchmarks & Regenerate Charts", type="primary")

    if run_live or not perf_csv.exists():
        with st.spinner("Running controlled benchmarks across all four algorithms..."):
            bench_df, _ = run_benchmarks(
                trials=trials,
                output_csv=perf_csv,
                charts_dir=charts_dir,
            )
        st.success(f"Benchmarks completed ({trials} trials/point) and saved to performance/benchmark_results.csv.")
    else:
        bench_df = pd.read_csv(perf_csv)

    st.markdown("### Runtime Comparison Charts")
    ch1, ch2 = st.columns(2)
    p_chart = charts_dir / "parcel_algorithms_runtime.png"
    g_chart = charts_dir / "graph_algorithms_runtime.png"
    k_chart = charts_dir / "knapsack_capacity_scaling.png"

    with ch1:
        if p_chart.exists():
            st.image(str(p_chart), caption="Merge Sort vs. 0/1 Knapsack (Fixed Capacity W=100)", width="stretch")
    with ch2:
        if g_chart.exists():
            st.image(str(g_chart), caption="Dijkstra Shortest Path vs. Nearest Neighbor TSP across (V, E)", width="stretch")

    if k_chart.exists():
        st.image(str(k_chart), caption="0/1 Knapsack Pseudo-Polynomial Scaling with Capacity W (Fixed n=50)", width="stretch")

    st.markdown("### Empirical Benchmark Results Table")
    display_cols = [
        "suite",
        "algorithm",
        "input_label",
        "parameter",
        "trials",
        "avg_time_ms",
        "min_time_ms",
        "max_time_ms",
        "theoretical_complexity",
    ]
    formatted_df = bench_df[display_cols].copy()
    for col in ["avg_time_ms", "min_time_ms", "max_time_ms"]:
        formatted_df[col] = formatted_df[col].round(4)
    st.dataframe(formatted_df, width="stretch", hide_index=True, height=340)

    st.markdown("### Complexity Summary & Optimization Recommendations")
    st.markdown(
        """
        | Algorithm | Time Complexity | Space Complexity | Empirical Behavior & Optimization Notes |
        | :--- | :--- | :--- | :--- |
        | **Merge Sort** | `O(n log n)` | `O(n)` | Scales smoothly from 10 to 1,000 parcels in sub-millisecond to low-millisecond range. Hybrid Timsort / insertion sort for small subarrays (`n <= 16`) can reduce recursion overhead. |
        | **0/1 Knapsack (2D DP)** | `O(n × W)` | `O(n × W)` | Grows linearly with both `n` and integer capacity `W`. For huge capacities (`W > 10^5`), scale weights by GCD or switch to branch-and-bound / meet-in-the-middle; if reconstruction isn't needed, use `O(W)` 1D DP array. |
        | **Dijkstra (Min-Heap)** | `O((V + E) log V)` | `O(V + E)` | Fast on sparse road networks using adjacency lists. Bidirectional Dijkstra or A* with Euclidean/Haversine coordinate heuristics can prune search space on large maps. |
        | **Nearest Neighbor TSP** | `O(k(V + E) log V + k²)` | `O(V + k²)` | Dominated by `k` Dijkstra runs for metric closure rather than the `O(k²)` greedy selection. Improving tour quality can be achieved with **2-opt local search** post-processing. |
        """
    )
