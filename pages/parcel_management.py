"""Page 2: Parcel Management (CRUD, CSV Upload, and Merge Sort Prioritization)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from modules.graph_manager import GraphManager
from modules.parcel_manager import ParcelManager
from modules.route_optimizer import RouteOptimizer
from utils.data_loader import DataValidationError, load_parcels
from utils.helpers import format_duration_ms, get_project_root


def render(graph_manager: GraphManager, optimizer: RouteOptimizer) -> None:
    """Render Parcel Management and Merge Sort page."""
    st.markdown(
        """
        <div class="page-header">
            <h1>Parcel Management & Merge Sort Prioritization</h1>
            <p>Manage incoming parcel consignments, upload custom CSV datasets, and prioritize deliveries in O(n log n) time using manual Merge Sort.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    manager = ParcelManager(st.session_state["parcels_df"])
    location_ids = st.session_state["locations_df"]["location_id"].tolist()

    # CSV Upload & Reset bar
    up_col1, up_col2 = st.columns([2.2, 1.0])
    with up_col1:
        uploaded_file = st.file_uploader(
            "Upload Custom Parcels CSV (columns: parcel_id, customer_name, destination, weight, priority, deadline, delivery_value)",
            type=["csv"],
        )
        if uploaded_file is not None:
            try:
                new_df = load_parcels(uploaded_file)
                st.session_state["parcels_df"] = new_df
                st.session_state["sort_result"] = None
                manager = ParcelManager(new_df)
                st.success(f"Loaded {len(new_df)} valid parcels from uploaded CSV.")
            except DataValidationError as exc:
                st.error(f"Invalid CSV file: {exc}")

    with up_col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Reset to Default Dataset", width="stretch"):
            default_path = get_project_root() / "data" / "parcels.csv"
            st.session_state["parcels_df"] = load_parcels(default_path)
            st.session_state["sort_result"] = None
            st.rerun()

    # CRUD Tabs
    tab_view, tab_add, tab_edit, tab_delete = st.tabs(
        ["All Parcels (Unsorted)", "Add Parcel", "Edit Parcel", "Delete Parcel"]
    )

    with tab_view:
        st.markdown(f"**Total Registered Parcels:** `{len(manager.df)}`")
        st.dataframe(manager.df, width="stretch", hide_index=True, height=320)

    with tab_add:
        with st.form("add_parcel_form", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            with c1:
                next_num = len(manager.df) + 1
                p_id = st.text_input("Parcel ID", value=f"P{next_num:03d}")
                c_name = st.text_input("Customer Name", value="")
            with c2:
                dest = st.selectbox("Destination", options=location_ids, index=min(1, len(location_ids) - 1))
                weight = st.number_input("Weight (kg)", min_value=1, max_value=500, value=10)
            with c3:
                priority = st.selectbox("Priority (5 = Critical)", options=[5, 4, 3, 2, 1], index=1)
                deadline = st.number_input("Deadline (hours)", min_value=1, max_value=240, value=8)
                value = st.number_input("Delivery Value ($)", min_value=10, max_value=10000, value=600, step=10)

            submitted = st.form_submit_button("Add Parcel", type="primary")
            if submitted:
                try:
                    manager.add_parcel(p_id, c_name, dest, int(weight), int(priority), int(deadline), int(value))
                    st.session_state["parcels_df"] = manager.df
                    st.session_state["sort_result"] = None
                    st.success(f"Parcel {p_id} added successfully.")
                    st.rerun()
                except DataValidationError as exc:
                    st.error(str(exc))

    with tab_edit:
        parcel_ids = manager.df["parcel_id"].tolist()
        selected_edit_id = st.selectbox("Select Parcel to Edit", options=parcel_ids, key="edit_select")
        row = manager.df[manager.df["parcel_id"] == selected_edit_id].iloc[0]
        with st.form("edit_parcel_form"):
            c1, c2, c3 = st.columns(3)
            with c1:
                e_name = st.text_input("Customer Name", value=str(row["customer_name"]))
                dest_idx = location_ids.index(str(row["destination"])) if str(row["destination"]) in location_ids else 0
                e_dest = st.selectbox("Destination", options=location_ids, index=dest_idx)
            with c2:
                e_weight = st.number_input("Weight (kg)", min_value=1, max_value=500, value=int(row["weight"]))
                e_priority = st.selectbox(
                    "Priority",
                    options=[5, 4, 3, 2, 1],
                    index=[5, 4, 3, 2, 1].index(int(row["priority"])),
                )
            with c3:
                e_deadline = st.number_input("Deadline (hours)", min_value=1, max_value=240, value=int(row["deadline"]))
                e_value = st.number_input("Delivery Value ($)", min_value=10, max_value=10000, value=int(row["delivery_value"]), step=10)

            save_edit = st.form_submit_button("Save Changes", type="primary")
            if save_edit:
                try:
                    manager.update_parcel(
                        selected_edit_id, e_name, e_dest, int(e_weight), int(e_priority), int(e_deadline), int(e_value)
                    )
                    st.session_state["parcels_df"] = manager.df
                    st.session_state["sort_result"] = None
                    st.success(f"Parcel {selected_edit_id} updated.")
                    st.rerun()
                except DataValidationError as exc:
                    st.error(str(exc))

    with tab_delete:
        del_id = st.selectbox("Select Parcel to Delete", options=manager.df["parcel_id"].tolist(), key="del_select")
        if st.button("Delete Selected Parcel", type="secondary"):
            try:
                manager.delete_parcel(del_id)
                st.session_state["parcels_df"] = manager.df
                st.session_state["sort_result"] = None
                st.success(f"Deleted parcel {del_id}.")
                st.rerun()
            except DataValidationError as exc:
                st.error(str(exc))

    st.markdown("---")
    st.markdown("### Merge Sort Execution & Prioritized Output")

    if st.button("Run Merge Sort Prioritization", type="primary"):
        st.session_state["sort_result"] = manager.sort_with_merge_sort()

    sort_res = st.session_state.get("sort_result") or manager.sort_with_merge_sort()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Parcels Sorted", f"{len(sort_res.sorted_parcels)}")
    m2.metric("Pairwise Comparisons", f"{sort_res.comparisons}")
    m3.metric("Execution Time", format_duration_ms(sort_res.execution_time))
    m4.metric("Time Complexity", "O(n log n)")

    col_orig, col_sorted = st.columns(2)
    with col_orig:
        st.markdown("#### Original Unsorted Parcel List")
        st.dataframe(manager.df, width="stretch", hide_index=True, height=340)

    with col_sorted:
        st.markdown("#### Sorted Parcel List (Merge Sort)")
        sorted_df = pd.DataFrame(sort_res.sorted_parcels)
        st.dataframe(sorted_df, width="stretch", hide_index=True, height=340)

    st.info(
        "**Merge Sort Explanation:** Divide-and-conquer recursively splits the parcel list into halves until single-element "
        "sublists remain, then merges pairs in linear O(n) time using our deterministic comparator: "
        "(1) **Earliest Deadline First** (`deadline` ascending), (2) **Highest Priority First** (`priority` descending), "
        "and (3) **Parcel ID** ascending as a stable tie-breaker. Guaranteed worst-case complexity: **O(n log n)** time and **O(n)** auxiliary space."
    )
