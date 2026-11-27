"""Page 3: Package Optimization via 0/1 Knapsack Dynamic Programming."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from algorithms.knapsack import solve_knapsack
from algorithms.merge_sort import merge_sort_parcels
from modules.graph_manager import GraphManager
from modules.route_optimizer import RouteOptimizer
from utils.helpers import format_duration_ms
from utils.visualization import plot_capacity_utilization


def render(graph_manager: GraphManager, optimizer: RouteOptimizer) -> None:
    """Render 0/1 Knapsack Package Optimization page."""
    st.markdown(
        """
        <div class="page-header">
            <h1>Optimal Package Selection — 0/1 Knapsack (Dynamic Programming)</h1>
            <p>Select the highest-value combination of indivisible parcels without exceeding vehicle weight capacity.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.info(
        "**Separation of Algorithmic Stages:** Stage 1 (Merge Sort) establishes the dispatch priority order by deadline and priority, "
        "while Stage 2 (0/1 Knapsack) independently maximizes total delivery value under the strict vehicle weight capacity constraint. "
        "Each parcel is either loaded completely (1) or left at the hub (0)."
    )

    col_ctrl1, col_ctrl2 = st.columns([1.2, 2.0])
    with col_ctrl1:
        cap_input = st.number_input(
            "Configure Vehicle Capacity W (kg)",
            min_value=1,
            max_value=2000,
            value=int(st.session_state["vehicle_capacity"]),
            step=5,
            key="knapsack_capacity_input",
        )
        st.session_state["vehicle_capacity"] = int(cap_input)

    with col_ctrl2:
        st.markdown("<br>", unsafe_allow_html=True)
        run_clicked = st.button("Run 0/1 Knapsack Optimization", type="primary")

    parcels_df: pd.DataFrame = st.session_state["parcels_df"]
    sorted_res = merge_sort_parcels(parcels_df.to_dict(orient="records"))
    ks_res = solve_knapsack(sorted_res.sorted_parcels, int(cap_input))

    if run_clicked:
        st.success(
            f"0/1 Knapsack completed in {format_duration_ms(ks_res.execution_time)}: "
            f"selected {len(ks_res.selected_ids)} parcels with total value {ks_res.max_value:,}."
        )

    # Summary Metrics
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Max Delivery Value", f"{ks_res.max_value:,}")
    m2.metric("Selected Weight", f"{ks_res.total_weight} kg")
    m3.metric("Remaining Capacity", f"{ks_res.remaining_capacity} kg")
    m4.metric("Selected / Rejected", f"{len(ks_res.selected_ids)} / {len(ks_res.rejected_ids)}")
    m5.metric("Execution Time", format_duration_ms(ks_res.execution_time))

    st.markdown("### Selected & Rejected Parcel IDs")
    id_col1, id_col2 = st.columns(2)
    with id_col1:
        st.success(f"**Selected Parcel IDs ({len(ks_res.selected_ids)}):** {', '.join(ks_res.selected_ids) or 'None'}")
    with id_col2:
        st.warning(f"**Rejected Parcel IDs ({len(ks_res.rejected_ids)}):** {', '.join(ks_res.rejected_ids) or 'None'}")

    # Capacity Utilization Chart
    st.markdown("### Capacity Utilization & Selection Breakdown")
    fig_cap = plot_capacity_utilization(
        total_weight=ks_res.total_weight,
        capacity=ks_res.capacity,
        selected_count=len(ks_res.selected_parcels),
        rejected_count=len(ks_res.rejected_parcels),
    )
    st.pyplot(fig_cap, width="stretch")

    # Selected & Rejected Tables
    t1, t2 = st.columns(2)
    with t1:
        st.markdown("#### Selected Parcels")
        sel_df = pd.DataFrame(ks_res.selected_parcels)
        if not sel_df.empty:
            st.dataframe(sel_df, width="stretch", hide_index=True, height=280)
        else:
            st.info("No parcels selected.")
    with t2:
        st.markdown("#### Rejected Parcels")
        rej_df = pd.DataFrame(ks_res.rejected_parcels)
        if not rej_df.empty:
            st.dataframe(rej_df, width="stretch", hide_index=True, height=280)
        else:
            st.info("All parcels fit within capacity!")

    # Complete DP Table Display
    st.markdown("### Dynamic Programming Table — `dp[i][w]`")
    st.caption(
        f"Rows represent parcels considered (0 to {len(sorted_res.sorted_parcels)}), columns represent sub-capacities (0 to {ks_res.capacity} kg). "
        f"Time Complexity: O(n × W) = O({len(sorted_res.sorted_parcels)} × {ks_res.capacity})."
    )

    row_labels = ["0 (Empty)"] + [
        f"{idx + 1}: {p['parcel_id']} (w={p['weight']}, v={p['delivery_value']})"
        for idx, p in enumerate(sorted_res.sorted_parcels)
    ]
    col_labels = [f"w={w}" for w in range(ks_res.capacity + 1)]

    if ks_res.capacity <= 250:
        dp_df = pd.DataFrame(ks_res.dp_table, index=row_labels, columns=col_labels)
        st.dataframe(dp_df, width="stretch", height=360)
    else:
        st.warning(
            f"Vehicle capacity W={ks_res.capacity} is large; displaying the final 100 capacity columns "
            "to keep the interactive browser responsive."
        )
        start_col = ks_res.capacity - 99
        sliced = [row[start_col:] for row in ks_res.dp_table]
        dp_df = pd.DataFrame(sliced, index=row_labels, columns=col_labels[start_col:])
        st.dataframe(dp_df, width="stretch", height=360)

    st.markdown(
        f"""
        <div class="info-card">
            <h4 style="margin-top:0;">DP Reconstruction Explanation</h4>
            <p style="margin-bottom:0;color:#334155;">
                The bottom-right cell <code>dp[{len(sorted_res.sorted_parcels)}][{ks_res.capacity}] = {ks_res.max_value}</code> stores the maximum achievable delivery value.
                Backtracking compares <code>dp[i][w]</code> against <code>dp[i-1][w]</code>: whenever they differ, parcel <i>i</i> was included and remaining capacity decreases by <code>w_i</code>.
                This yields <b>{len(ks_res.selected_ids)}</b> parcels weighing <b>{ks_res.total_weight} kg</b> out of <b>{ks_res.capacity} kg</b> ({ks_res.remaining_capacity} kg spare).
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
