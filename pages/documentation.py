"""Page 6: In-App Technical Documentation & Algorithmic Reference."""

from __future__ import annotations

import streamlit as st

from modules.graph_manager import GraphManager
from modules.route_optimizer import RouteOptimizer


def render(graph_manager: GraphManager, optimizer: RouteOptimizer) -> None:
    """Render comprehensive algorithmic and architectural documentation page."""
    st.markdown(
        """
        <div class="page-header">
            <h1>System & Algorithm Documentation</h1>
            <p>Theoretical foundations, mathematical formulations, complexity proofs, and architectural design of the Smart Courier Planning & Optimization System.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### 1. How the Four Algorithms Work Together")
    st.markdown(
        """
        The system decomposes last-mile courier dispatch into three strictly decoupled algorithmic stages:
        1. **Stage 1 — Parcel Prioritization (Merge Sort):** Sorts incoming parcels deterministically by earliest deadline first, then highest priority, then parcel ID. This establishes processing visibility for dispatchers.
        2. **Stage 2 — Cargo Loading (0/1 Knapsack DP):** Independently selects the subset of parcels that maximizes total delivery value without exceeding vehicle weight capacity `W`.
        3. **Stage 3 — Route Planning (Dijkstra + Nearest Neighbor TSP):** Computes exact shortest-path distances between the depot and all destinations of the selected parcels (metric closure via Dijkstra), then constructs an efficient delivery loop with Nearest Neighbor TSP and expands every hop into physical road segments.
        """
    )

    st.markdown("### 2. Mathematical Formulations & Complexity")

    with st.expander("A. Merge Sort — Parcel Prioritization (O(n log n))", expanded=True):
        st.markdown(
            """
            - **Order Relation:** Parcel $a \\prec b$ iff $(d_a, -p_a, \\text{id}_a) < (d_b, -p_b, \\text{id}_b)$, where $d$ is deadline (hours), $p$ is priority ($1..5$), and $\\text{id}$ is parcel ID.
            - **Recurrence:**
            """
        )
        st.latex(r"T(n) = 2T\!\left(\frac{n}{2}\right) + \Theta(n) \implies T(n) = \Theta(n \log n)")
        st.markdown("- **Space Complexity:** $\\Theta(n)$ auxiliary arrays during merge.")

    with st.expander("B. 0/1 Knapsack — Optimal Package Selection (O(n × W))", expanded=True):
        st.markdown(
            """
            - **Objective:** Maximize $\\sum_{i=1}^{n} v_i x_i$ subject to $\\sum_{i=1}^{n} w_i x_i \\le W$ with $x_i \\in \\{0, 1\\}$.
            - **DP Recurrence:**
            """
        )
        st.latex(
            r"dp[i][w] = \begin{cases} dp[i-1][w] & \text{if } w_i > w \\ \max\big(dp[i-1][w],\; v_i + dp[i-1][w - w_i]\big) & \text{if } w_i \le w \end{cases}"
        )
        st.markdown(
            "- **Complexity:** Pseudo-polynomial $\\mathcal{O}(n \\times W)$ time and $\\mathcal{O}(n \\times W)$ space for full backtracking reconstruction."
        )

    with st.expander("C. Dijkstra's Algorithm — Shortest Path (O((V + E) log V))", expanded=True):
        st.markdown(
            """
            - **Graph Model:** Connected weighted road network $G = (V, E, w)$ with $w(u, v) > 0$ stored as an adjacency list.
            - **Relaxation Rule:** For extracted minimum-distance vertex $u$ and neighbor $v$:
            """
        )
        st.latex(r"\text{if } \text{dist}[u] + w(u, v) < \text{dist}[v] \implies \text{dist}[v] \leftarrow \text{dist}[u] + w(u, v),\; \text{pred}[v] \leftarrow u")
        st.markdown("- **Complexity:** $\\mathcal{O}((V + E) \\log V)$ with binary min-heap (`heapq`) and $\\mathcal{O}(V + E)$ space.")

    with st.expander("D. Nearest Neighbor TSP — Route Approximation", expanded=True):
        st.markdown(
            """
            - **Metric Closure:** Run Dijkstra from each stop $s \\in S = \\{\\text{Depot}\\} \\cup D_{\\text{selected}}$ to obtain shortest-path matrix $M[u][v]$.
            - **Greedy Selection:** From current stop $u$, choose $v^* = \\arg\\min_{v \\in U} M[u][v]$, repeat until $U = \\emptyset$, then return to Depot.
            - **Complexity:** $\\mathcal{O}(k(V + E)\\log V + k^2)$ where $k = |S|$.
            """
        )

    st.markdown("### 3. Limitations & Future Scope")
    st.markdown(
        """
        - **Heuristic Optimality Gap:** Nearest Neighbor TSP does not guarantee the globally shortest tour; adding **2-opt / 3-opt local search** or Held-Karp exact DP for small $k$ can improve tour distance.
        - **Single-Vehicle Scope:** Currently models one courier vehicle of capacity $W$; future versions can generalize to **Multi-Vehicle Routing (CVRP)** with time windows (**VRPTW**).
        - **Pseudo-Polynomial Knapsack:** Large continuous or fractional weights require scaling or integer rounding; future work could support branch-and-bound or fractional relaxations when parcels are divisible.
        - **Static Road Weights:** Road distances are static; integrating live traffic multipliers or time-dependent edge weights is a natural extension.
        """
    )
