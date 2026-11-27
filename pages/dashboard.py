"""Page 1: Executive Dashboard summarizing all optimization stages."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from modules.graph_manager import GraphManager
from modules.route_optimizer import RouteOptimizer
from utils.helpers import format_duration_ms
from utils.visualization import plot_capacity_utilization, plot_delivery_network


def _kpi_card(label: str, value: str, subtext: str) -> str:
    """Render clean HTML KPI card."""
    return f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-sub">{subtext}</div>
    </div>
    """


def render(graph_manager: GraphManager, optimizer: RouteOptimizer) -> None:
    """Render main dashboard overview."""
    st.markdown(
        """
        <div class="page-header">
            <h1>Smart Courier Planning & Optimization Dashboard</h1>
            <p>End-to-end algorithmic dispatch pipeline: Merge Sort prioritization, 0/1 Knapsack cargo loading, Dijkstra shortest paths, and Nearest Neighbor TSP routing.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    parcels_df: pd.DataFrame = st.session_state["parcels_df"]
    capacity: int = int(st.session_state["vehicle_capacity"])
    depot_id: str = str(st.session_state["depot_id"])

    pipeline = optimizer.run_pipeline(
        parcels=parcels_df.to_dict(orient="records"),
        vehicle_capacity=capacity,
    )
    sort_res = pipeline.sort_result
    ks_res = pipeline.knapsack_result
    tsp_res = pipeline.tsp_result

    # 6 Core KPI Cards
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            _kpi_card(
                "Total Parcels",
                f"{len(parcels_df)}",
                f"Total Cargo Weight: {int(parcels_df['weight'].sum())} kg",
            ),
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            _kpi_card(
                "Selected Parcels (Knapsack)",
                f"{len(ks_res.selected_parcels)}",
                f"Rejected: {len(ks_res.rejected_parcels)} | Value: {ks_res.max_value:,}",
            ),
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            _kpi_card(
                "Vehicle Capacity & Load",
                f"{ks_res.total_weight} / {capacity} kg",
                f"Remaining: {ks_res.remaining_capacity} kg ({(ks_res.total_weight / capacity * 100) if capacity else 0:.1f}% full)",
            ),
            unsafe_allow_html=True,
        )

    c4, c5, c6 = st.columns(3)
    with c4:
        st.markdown(
            _kpi_card(
                "Delivery Destinations",
                f"{len(pipeline.selected_destinations)} stops",
                f"Network Hubs: {len(st.session_state['locations_df'])} locations",
            ),
            unsafe_allow_html=True,
        )
    with c5:
        st.markdown(
            _kpi_card(
                "Estimated Route Distance",
                f"{tsp_res.total_distance:.2f} km",
                f"Depot: {depot_id} | Legs: {len(tsp_res.legs)}",
            ),
            unsafe_allow_html=True,
        )
    with c6:
        total_ms = sort_res.execution_time + ks_res.execution_time + tsp_res.execution_time
        st.markdown(
            _kpi_card(
                "Pipeline Execution Time",
                format_duration_ms(total_ms),
                "Merge Sort + DP Knapsack + Dijkstra + TSP",
            ),
            unsafe_allow_html=True,
        )

    st.markdown("### Pipeline Stage Summary")
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown(
            f"""
            <div class="info-card">
                <span class="badge-navy">Stage 1 • O(n log n)</span>
                <h4 style="margin:8px 0 4px 0;">Merge Sort Prioritization</h4>
                <p style="font-size:0.88rem;color:#475569;margin:0;">
                    Sorted <b>{len(sort_res.sorted_parcels)}</b> parcels by earliest deadline, highest priority, and parcel ID.<br>
                    Comparisons: <b>{sort_res.comparisons}</b> • Time: <b>{format_duration_ms(sort_res.execution_time)}</b>
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            f"""
            <div class="info-card">
                <span class="badge-teal">Stage 2 • O(n × W)</span>
                <h4 style="margin:8px 0 4px 0;">0/1 Knapsack Selection</h4>
                <p style="font-size:0.88rem;color:#475569;margin:0;">
                    Maximized value to <b>{ks_res.max_value:,}</b> within <b>{capacity} kg</b> capacity.<br>
                    Loaded: <b>{len(ks_res.selected_ids)}</b> parcels • Time: <b>{format_duration_ms(ks_res.execution_time)}</b>
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            f"""
            <div class="info-card">
                <span class="badge-teal">Stage 3 • Dijkstra + NN TSP</span>
                <h4 style="margin:8px 0 4px 0;">Optimized Dispatch Route</h4>
                <p style="font-size:0.88rem;color:#475569;margin:0;">
                    Tour sequence: <b>{' → '.join(tsp_res.tour_stops)}</b><br>
                    Total Distance: <b>{tsp_res.total_distance:.2f} km</b> • Time: <b>{format_duration_ms(tsp_res.execution_time)}</b>
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    left_col, right_col = st.columns([1.15, 1.0])
    with left_col:
        st.markdown("### Active Route Network Overview")
        fig_net = plot_delivery_network(
            locations_df=st.session_state["locations_df"],
            routes_df=st.session_state["routes_df"],
            depot_id=depot_id,
            tsp_route=tsp_res.full_expanded_route,
            selected_stops=pipeline.selected_destinations,
            title=f"Optimized Dispatch Tour ({tsp_res.total_distance:.2f} km)",
        )
        st.pyplot(fig_net, width="stretch")

    with right_col:
        st.markdown("### Capacity & Cargo Split")
        fig_cap = plot_capacity_utilization(
            total_weight=ks_res.total_weight,
            capacity=capacity,
            selected_count=len(ks_res.selected_parcels),
            rejected_count=len(ks_res.rejected_parcels),
        )
        st.pyplot(fig_cap, width="stretch")

        st.markdown("### Top Selected Parcels for Dispatch")
        selected_df = pd.DataFrame(ks_res.selected_parcels)
        if not selected_df.empty:
            st.dataframe(
                selected_df[["parcel_id", "destination", "weight", "priority", "deadline", "delivery_value"]],
                width="stretch",
                hide_index=True,
                height=240,
            )
        else:
            st.info("No parcels fit within the current vehicle capacity.")
