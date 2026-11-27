"""Page 4: Route Planning (Dijkstra Shortest Path & Nearest Neighbor TSP)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from modules.graph_manager import GraphManager
from modules.route_optimizer import RouteOptimizer
from utils.helpers import format_duration_ms
from utils.visualization import plot_delivery_network


def render(graph_manager: GraphManager, optimizer: RouteOptimizer) -> None:
    """Render Route Planning page with Dijkstra and Nearest Neighbor TSP."""
    st.markdown(
        """
        <div class="page-header">
            <h1>Route Planning — Dijkstra Shortest Path & Nearest Neighbor TSP</h1>
            <p>Explore the weighted road network, compute exact shortest paths via Dijkstra's algorithm, and plan the complete dispatch tour.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    locations_df: pd.DataFrame = st.session_state["locations_df"]
    routes_df: pd.DataFrame = st.session_state["routes_df"]
    parcels_df: pd.DataFrame = st.session_state["parcels_df"]
    depot_id: str = str(st.session_state["depot_id"])
    capacity: int = int(st.session_state["vehicle_capacity"])

    loc_ids = locations_df["location_id"].tolist()

    tab_dijk, tab_tsp, tab_graph = st.tabs(
        ["Dijkstra Shortest Path", "Nearest Neighbor TSP Tour", "Graph Representation"]
    )

    with tab_dijk:
        st.markdown("### Point-to-Point Shortest Path Query")
        col_s, col_t, col_btn = st.columns([1.3, 1.3, 1.0])
        with col_s:
            src_node = st.selectbox(
                "Source Location",
                options=loc_ids,
                index=loc_ids.index(depot_id) if depot_id in loc_ids else 0,
                format_func=graph_manager.get_node_label,
                key="dijk_src",
            )
        with col_t:
            default_target_idx = min(6, len(loc_ids) - 1)
            dst_node = st.selectbox(
                "Destination Location",
                options=loc_ids,
                index=default_target_idx,
                format_func=graph_manager.get_node_label,
                key="dijk_dst",
            )
        with col_btn:
            st.markdown("<br>", unsafe_allow_html=True)
            st.button("Compute Shortest Path", type="primary", key="run_dijk_btn")

        path, distance, path_time = graph_manager.shortest_path_between(src_node, dst_node)
        all_dist_df, all_time = graph_manager.shortest_paths_from(depot_id)

        d1, d2, d3 = st.columns(3)
        if path:
            d1.metric("Shortest Distance", f"{distance:.2f} km")
            d2.metric("Path Hops", f"{max(0, len(path) - 1)} edges")
            d3.metric("Dijkstra Runtime", format_duration_ms(path_time))
            named_path = " → ".join(graph_manager.get_node_label(n) for n in path)
            st.success(f"**Shortest Path Sequence:** `{ ' -> '.join(path) }` ({named_path})")
        else:
            d1.metric("Shortest Distance", "Unreachable")
            d2.metric("Path Hops", "-")
            d3.metric("Dijkstra Runtime", format_duration_ms(path_time))
            st.error(f"No path exists from {src_node} to {dst_node}.")

        left_d, right_d = st.columns([1.2, 1.0])
        with left_d:
            fig_dijk = plot_delivery_network(
                locations_df=locations_df,
                routes_df=routes_df,
                depot_id=depot_id,
                highlight_path=path,
                title=f"Dijkstra Shortest Path: {src_node} → {dst_node} ({distance:.2f} km)" if path else "Network Graph",
            )
            st.pyplot(fig_dijk, width="stretch")

        with right_d:
            st.markdown(f"#### Shortest Distances from Depot ({depot_id})")
            st.caption(f"All-destinations Dijkstra pass completed in {format_duration_ms(all_time)} • Complexity: O((V + E) log V)")
            st.dataframe(all_dist_df, width="stretch", hide_index=True, height=390)

    with tab_tsp:
        st.markdown("### Nearest Neighbor TSP Tour (Metric Closure via Dijkstra)")
        pipeline = optimizer.run_pipeline(
            parcels=parcels_df.to_dict(orient="records"),
            vehicle_capacity=capacity,
        )
        tsp_res = pipeline.tsp_result

        if tsp_res.unreachable_nodes:
            st.warning(
                f"Unreachable selected destinations excluded from route: {', '.join(tsp_res.unreachable_nodes)}"
            )

        t1, t2, t3, t4 = st.columns(4)
        t1.metric("Total Tour Distance", f"{tsp_res.total_distance:.2f} km")
        t2.metric("Delivery Stops Visited", f"{len(pipeline.selected_destinations)}")
        t3.metric("Dijkstra Closure Time", format_duration_ms(tsp_res.dijkstra_time))
        t4.metric("Nearest Neighbor Time", format_duration_ms(tsp_res.tsp_time))

        st.success(f"**Delivery Stop Sequence:** `{' -> '.join(tsp_res.tour_stops)}`")
        st.info(f"**Expanded Physical Graph Path:** `{' -> '.join(tsp_res.full_expanded_route)}`")

        col_map, col_legs = st.columns([1.25, 1.0])
        with col_map:
            fig_tsp = plot_delivery_network(
                locations_df=locations_df,
                routes_df=routes_df,
                depot_id=depot_id,
                tsp_route=tsp_res.full_expanded_route,
                selected_stops=pipeline.selected_destinations,
                title=f"Nearest Neighbor TSP Route — Total {tsp_res.total_distance:.2f} km",
            )
            st.pyplot(fig_tsp, width="stretch")

        with col_legs:
            st.markdown("#### Route Leg Breakdown")
            legs_rows = [
                {
                    "Leg": idx + 1,
                    "From": leg.from_node,
                    "To": leg.to_node,
                    "Distance (km)": leg.distance,
                    "Expanded Graph Path": " -> ".join(leg.expanded_path),
                }
                for idx, leg in enumerate(tsp_res.legs)
            ]
            st.dataframe(pd.DataFrame(legs_rows), width="stretch", hide_index=True, height=320)

            st.markdown(
                """
                <div class="info-card">
                    <b>Heuristic Note:</b> Nearest Neighbor greedily visits the closest unvisited stop in
                    <code>O(k²)</code> time over Dijkstra's metric closure (<code>O(k(V + E) log V)</code>).
                    Because TSP is NP-hard, Nearest Neighbor provides a fast approximation and does <b>not</b>
                    guarantee the globally shortest tour.
                </div>
                """,
                unsafe_allow_html=True,
            )

    with tab_graph:
        st.markdown("### Adjacency List & Network Topology")
        g1, g2, g3 = st.columns(3)
        g1.metric("Vertices (V)", f"{len(locations_df)}")
        g2.metric("Edges (E)", f"{len(routes_df)}")
        g3.metric("Representation", "Adjacency List")

        st.markdown("#### Adjacency List Table")
        st.dataframe(graph_manager.adjacency_table_df(), width="stretch", hide_index=True)

        c_loc, c_edge = st.columns(2)
        with c_loc:
            st.markdown("#### Locations Dataset")
            st.dataframe(locations_df, width="stretch", hide_index=True, height=280)
        with c_edge:
            st.markdown("#### Weighted Routes Dataset")
            st.dataframe(routes_df, width="stretch", hide_index=True, height=280)
