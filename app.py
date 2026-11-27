"""Smart Courier Planning & Optimization System — Main Streamlit Application."""

from __future__ import annotations

import streamlit as st

from modules.graph_manager import GraphManager
from modules.route_optimizer import RouteOptimizer
from pages import (
    dashboard,
    documentation,
    package_optimization,
    parcel_management,
    performance_analysis,
    route_planning,
)
from utils.data_loader import load_locations, load_parcels, load_routes
from utils.helpers import get_project_root

st.set_page_config(
    page_title="Smart Courier Planning & Optimization System",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _inject_custom_css() -> None:
    """Apply clean dark navy, white, and teal corporate logistics styling."""
    st.markdown(
        """
        <style>
        /* Main background */
        .stApp {
            background-color: #F8FAFC;
            color: #0F172A;
        }
        /* Sidebar styling */
        section[data-testid="stSidebar"] {
            background-color: #0F172A;
            border-right: 1px solid #1E293B;
        }
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3,
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] span,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] .stMarkdown {
            color: #F8FAFC !important;
        }
        section[data-testid="stSidebar"] div[data-baseweb="select"] > div,
        section[data-testid="stSidebar"] div[data-baseweb="input"] > div,
        section[data-testid="stSidebar"] input {
            background-color: #1E293B !important;
            color: #F8FAFC !important;
            border-color: #334155 !important;
        }
        section[data-testid="stSidebar"] svg {
            fill: #F8FAFC !important;
            color: #F8FAFC !important;
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] label {
            background-color: #1E293B;
            border: 1px solid #334155;
            border-radius: 8px;
            padding: 8px 12px;
            margin-bottom: 6px;
            transition: border-color 0.15s ease;
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
            border-color: #0D9488;
        }
        /* Header banner */
        .page-header {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-left: 5px solid #0D9488;
            border-radius: 10px;
            padding: 18px 22px;
            margin-bottom: 18px;
        }
        .page-header h1 {
            margin: 0;
            font-size: 1.55rem;
            color: #0F172A;
            font-weight: 700;
        }
        .page-header p {
            margin: 4px 0 0 0;
            color: #475569;
            font-size: 0.94rem;
        }
        /* KPI cards */
        .kpi-card {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-top: 3px solid #0D9488;
            border-radius: 10px;
            padding: 14px 16px;
            margin-bottom: 10px;
        }
        .kpi-label {
            font-size: 0.78rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #64748B;
            margin-bottom: 4px;
        }
        .kpi-value {
            font-size: 1.55rem;
            font-weight: 700;
            color: #0F172A;
            line-height: 1.2;
        }
        .kpi-sub {
            font-size: 0.8rem;
            color: #0D9488;
            margin-top: 4px;
            font-weight: 500;
        }
        /* Section containers */
        .info-card {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            padding: 16px 20px;
            margin-bottom: 14px;
        }
        .badge-teal {
            display: inline-block;
            background-color: #CCFBF1;
            color: #0F766E;
            padding: 2px 10px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
        }
        .badge-navy {
            display: inline-block;
            background-color: #E2E8F0;
            color: #0F172A;
            padding: 2px 10px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
        }
        /* Buttons */
        .stButton > button[kind="primary"] {
            background-color: #0D9488;
            border-color: #0D9488;
            color: #FFFFFF;
        }
        .stButton > button[kind="primary"]:hover {
            background-color: #0F766E;
            border-color: #0F766E;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _init_session_state() -> None:
    """Initialize datasets and shared optimization parameters in session state."""
    root = get_project_root()
    data_dir = root / "data"

    if "parcels_df" not in st.session_state:
        st.session_state["parcels_df"] = load_parcels(data_dir / "parcels.csv")
    if "locations_df" not in st.session_state:
        st.session_state["locations_df"] = load_locations(data_dir / "locations.csv")
    if "routes_df" not in st.session_state:
        st.session_state["routes_df"] = load_routes(data_dir / "routes.csv")
    if "vehicle_capacity" not in st.session_state:
        st.session_state["vehicle_capacity"] = 80
    if "depot_id" not in st.session_state:
        st.session_state["depot_id"] = str(st.session_state["locations_df"].iloc[0]["location_id"])
    if "sort_result" not in st.session_state:
        st.session_state["sort_result"] = None


def main() -> None:
    """Render sidebar navigation and route to the active page."""
    _inject_custom_css()
    _init_session_state()

    with st.sidebar:
        st.markdown("## Smart Courier System")
        st.caption("DAA & Route Optimization Suite")
        st.markdown("---")

        pages = {
            "Dashboard": dashboard,
            "Parcel Management": parcel_management,
            "Package Optimization": package_optimization,
            "Route Planning": route_planning,
            "Performance Analysis": performance_analysis,
            "Documentation": documentation,
        }
        selected_page = st.radio(
            "Navigation",
            list(pages.keys()),
            label_visibility="collapsed",
        )

        st.markdown("---")
        st.markdown("**Active Fleet Settings**")
        loc_df = st.session_state["locations_df"]
        loc_ids = loc_df["location_id"].tolist()
        current_depot = st.session_state["depot_id"]
        depot_idx = loc_ids.index(current_depot) if current_depot in loc_ids else 0
        st.session_state["depot_id"] = st.selectbox(
            "Courier Depot",
            options=loc_ids,
            index=depot_idx,
            format_func=lambda x: f"{x} - {loc_df.loc[loc_df['location_id'] == x, 'location_name'].values[0]}",
        )
        st.session_state["vehicle_capacity"] = st.number_input(
            "Vehicle Capacity (kg)",
            min_value=1,
            max_value=2000,
            value=int(st.session_state["vehicle_capacity"]),
            step=5,
        )
        st.markdown("---")
        st.caption("Local Offline Engine • Python + Streamlit")

    graph_manager = GraphManager(
        locations_df=st.session_state["locations_df"],
        routes_df=st.session_state["routes_df"],
    )
    optimizer = RouteOptimizer(
        graph_manager=graph_manager,
        depot_id=st.session_state["depot_id"],
    )

    pages[selected_page].render(
        graph_manager=graph_manager,
        optimizer=optimizer,
    )


if __name__ == "__main__":
    main()
