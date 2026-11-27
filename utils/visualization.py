"""Matplotlib and NetworkX chart generators with consistent navy/teal styling."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Optional

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd

from utils.helpers import (
    AMBER_HIGHLIGHT,
    BORDER_SUBTLE,
    NAVY_PRIMARY,
    NAVY_SECONDARY,
    SLATE_MUTED,
    TEAL_ACCENT,
)


def _apply_clean_axes_style(ax: plt.Axes) -> None:
    """Apply crisp, minimal corporate chart styling."""
    ax.set_facecolor("#FFFFFF")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.tick_params(colors=NAVY_SECONDARY, labelsize=9)
    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")


def plot_capacity_utilization(
    total_weight: int,
    capacity: int,
    selected_count: int,
    rejected_count: int,
) -> plt.Figure:
    """Create a two-panel visualization of vehicle capacity usage and selection split."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0), dpi=140)
    fig.patch.set_facecolor("#FFFFFF")

    remaining = max(0, capacity - total_weight)
    used_pct = (total_weight / capacity * 100.0) if capacity > 0 else 0.0

    # Left: Horizontal stacked bar for weight capacity
    ax1.barh(["Vehicle Load"], [total_weight], color=TEAL_ACCENT, height=0.45, label=f"Loaded ({total_weight} kg)")
    ax1.barh(["Vehicle Load"], [remaining], left=[total_weight], color="#E2E8F0", height=0.45, label=f"Remaining ({remaining} kg)")
    ax1.set_xlim(0, max(capacity, 1) * 1.08)
    ax1.set_xlabel("Weight (kg)", color=NAVY_PRIMARY, fontsize=10, fontweight="bold")
    ax1.set_title(f"Capacity Utilization ({used_pct:.1f}%)", color=NAVY_PRIMARY, fontsize=11, fontweight="bold", pad=10)
    _apply_clean_axes_style(ax1)
    ax1.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax1.grid(axis="y", visible=False)
    ax1.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor=BORDER_SUBTLE, fontsize=8.5)

    # Right: Selected vs Rejected counts
    bars = ax2.bar(
        ["Selected", "Rejected"],
        [selected_count, rejected_count],
        color=[NAVY_PRIMARY, SLATE_MUTED],
        width=0.48,
    )
    ax2.set_ylabel("Number of Parcels", color=NAVY_PRIMARY, fontsize=10, fontweight="bold")
    ax2.set_title("Knapsack Selection Breakdown", color=NAVY_PRIMARY, fontsize=11, fontweight="bold", pad=10)
    _apply_clean_axes_style(ax2)
    max_bar = max(selected_count, rejected_count, 1)
    ax2.set_ylim(0, max_bar * 1.22)
    for bar in bars:
        h = bar.get_height()
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            h + max_bar * 0.03,
            f"{int(h)}",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
            color=NAVY_PRIMARY,
        )

    fig.tight_layout(pad=1.6)
    return fig


def plot_delivery_network(
    locations_df: pd.DataFrame,
    routes_df: pd.DataFrame,
    depot_id: str = "LOC01",
    highlight_path: Optional[list[str]] = None,
    tsp_route: Optional[list[str]] = None,
    selected_stops: Optional[Iterable[str]] = None,
    title: str = "Courier Delivery Network Graph",
) -> plt.Figure:
    """Render delivery network using NetworkX positioned by geographic coordinates."""
    G = nx.Graph()
    pos: dict[str, tuple[float, float]] = {}
    labels: dict[str, str] = {}

    for _, row in locations_df.iterrows():
        loc_id = str(row["location_id"])
        G.add_node(loc_id)
        pos[loc_id] = (float(row["longitude"]), float(row["latitude"]))
        short_name = str(row["location_name"]).split("(")[0].strip()
        if len(short_name) > 16:
            short_name = short_name[:14] + ".."
        labels[loc_id] = f"{loc_id}\n{short_name}"

    for _, row in routes_df.iterrows():
        u = str(row["source"])
        v = str(row["destination"])
        d = float(row["distance"])
        if u not in G:
            G.add_node(u)
        if v not in G:
            G.add_node(v)
        G.add_edge(u, v, weight=d)

    if len(pos) < len(G.nodes):
        spring_pos = nx.spring_layout(G, seed=42)
        for node in G.nodes:
            if node not in pos:
                pos[node] = tuple(spring_pos[node])

    fig, ax = plt.subplots(figsize=(10.5, 6.2), dpi=150)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#F8FAFC")

    # Base edges
    nx.draw_networkx_edges(
        G,
        pos,
        ax=ax,
        edge_color="#CBD5E1",
        width=1.6,
        alpha=0.85,
    )

    edge_labels = {(u, v): f"{d['weight']:.1f} km" for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(
        G,
        pos,
        edge_labels=edge_labels,
        ax=ax,
        font_size=7.0,
        font_color="#475569",
        bbox={"boxstyle": "round,pad=0.15", "fc": "#FFFFFF", "ec": "none", "alpha": 0.78},
    )

    # Highlight Dijkstra shortest path or TSP route
    route_edges: list[tuple[str, str]] = []
    route_color = TEAL_ACCENT
    if tsp_route and len(tsp_route) > 1:
        route_edges = [(tsp_route[i], tsp_route[i + 1]) for i in range(len(tsp_route) - 1)]
        route_color = TEAL_ACCENT
    elif highlight_path and len(highlight_path) > 1:
        route_edges = [(highlight_path[i], highlight_path[i + 1]) for i in range(len(highlight_path) - 1)]
        route_color = AMBER_HIGHLIGHT

    if route_edges:
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=route_edges,
            ax=ax,
            edge_color=route_color,
            width=3.6,
            alpha=0.95,
        )

    selected_set = set(selected_stops or [])
    path_set = set(highlight_path or []) | set(tsp_route or [])

    node_colors = []
    node_sizes = []
    for node in G.nodes:
        if node == depot_id:
            node_colors.append(NAVY_PRIMARY)
            node_sizes.append(880)
        elif node in selected_set:
            node_colors.append(TEAL_ACCENT)
            node_sizes.append(720)
        elif node in path_set:
            node_colors.append(AMBER_HIGHLIGHT)
            node_sizes.append(640)
        else:
            node_colors.append("#475569")
            node_sizes.append(540)

    nx.draw_networkx_nodes(
        G,
        pos,
        ax=ax,
        node_color=node_colors,
        node_size=node_sizes,
        edgecolors="#FFFFFF",
        linewidths=2.0,
    )

    # Offset labels slightly downward for clarity
    label_pos = {n: (x, y - 0.0085) for n, (x, y) in pos.items()}
    for node, (lx, ly) in label_pos.items():
        ax.text(
            lx,
            ly,
            labels.get(node, node),
            fontsize=7.3,
            fontweight="bold" if node == depot_id or node in selected_set else "normal",
            color=NAVY_PRIMARY,
            ha="center",
            va="top",
            bbox={"boxstyle": "round,pad=0.18", "fc": "#FFFFFF", "ec": "#E2E8F0", "alpha": 0.9},
        )

    # Legend
    from matplotlib.lines import Line2D

    legend_handles = [
        Line2D([0], [0], marker="o", color="w", label="Depot", markerfacecolor=NAVY_PRIMARY, markersize=10),
        Line2D([0], [0], marker="o", color="w", label="Selected Delivery Stop", markerfacecolor=TEAL_ACCENT, markersize=9),
        Line2D([0], [0], marker="o", color="w", label="Transit / Other Hub", markerfacecolor="#475569", markersize=8),
    ]
    if tsp_route and len(tsp_route) > 1:
        legend_handles.append(Line2D([0], [0], color=TEAL_ACCENT, lw=3, label="TSP Optimized Route"))
    elif highlight_path and len(highlight_path) > 1:
        legend_handles.append(Line2D([0], [0], color=AMBER_HIGHLIGHT, lw=3, label="Dijkstra Shortest Path"))

    ax.legend(
        handles=legend_handles,
        loc="upper left",
        frameon=True,
        facecolor="#FFFFFF",
        edgecolor=BORDER_SUBTLE,
        fontsize=8.2,
    )

    ax.set_title(title, fontsize=12, fontweight="bold", color=NAVY_PRIMARY, pad=12)
    ax.set_xlabel("Longitude", fontsize=9, color=SLATE_MUTED)
    ax.set_ylabel("Latitude", fontsize=9, color=SLATE_MUTED)
    ax.margins(0.14)
    ax.tick_params(labelsize=8, colors=SLATE_MUTED)
    for spine in ax.spines.values():
        spine.set_color(BORDER_SUBTLE)

    fig.tight_layout()
    return fig


def generate_runtime_charts(
    benchmark_df: pd.DataFrame,
    output_dir: Path,
) -> dict[str, Path]:
    """Generate and save runtime comparison PNG charts from benchmark DataFrame."""
    output_dir.mkdir(parents=True, exist_ok=True)
    saved_paths: dict[str, Path] = {}

    parcel_df = benchmark_df[benchmark_df["suite"] == "parcel_algorithms"].copy()
    graph_df = benchmark_df[benchmark_df["suite"] == "graph_algorithms"].copy()
    cap_df = benchmark_df[benchmark_df["suite"] == "knapsack_capacity"].copy()

    # Chart 1: Parcel Algorithms Runtime (Merge Sort vs 0/1 Knapsack at fixed W=100)
    if not parcel_df.empty:
        fig, ax = plt.subplots(figsize=(8.8, 4.8), dpi=150)
        fig.patch.set_facecolor("#FFFFFF")
        for algo, color, marker in [
            ("Merge Sort", NAVY_PRIMARY, "o"),
            ("0/1 Knapsack (W=100)", TEAL_ACCENT, "s"),
        ]:
            sub = parcel_df[parcel_df["algorithm"] == algo].sort_values("input_size")
            if not sub.empty:
                ax.plot(
                    sub["input_size"],
                    sub["avg_time_ms"],
                    marker=marker,
                    linewidth=2.4,
                    markersize=7,
                    color=color,
                    label=algo,
                )
        ax.set_title("Parcel Algorithms Runtime vs. Number of Parcels (n)", color=NAVY_PRIMARY, fontsize=12, fontweight="bold", pad=10)
        ax.set_xlabel("Number of Parcels (n)", color=NAVY_PRIMARY, fontsize=10, fontweight="bold")
        ax.set_ylabel("Average Execution Time (ms)", color=NAVY_PRIMARY, fontsize=10, fontweight="bold")
        _apply_clean_axes_style(ax)
        ax.legend(frameon=True, facecolor="#FFFFFF", edgecolor=BORDER_SUBTLE)
        fig.tight_layout()
        p1 = output_dir / "parcel_algorithms_runtime.png"
        fig.savefig(p1, dpi=150)
        plt.close(fig)
        saved_paths["parcel_runtime"] = p1

    # Chart 2: Graph Algorithms Runtime (Dijkstra vs Nearest Neighbor TSP)
    if not graph_df.empty:
        fig, ax = plt.subplots(figsize=(8.8, 4.8), dpi=150)
        fig.patch.set_facecolor("#FFFFFF")
        for algo, color, marker in [
            ("Dijkstra Shortest Path", NAVY_PRIMARY, "o"),
            ("Nearest Neighbor TSP", TEAL_ACCENT, "^"),
        ]:
            sub = graph_df[graph_df["algorithm"] == algo].sort_values("input_size")
            if not sub.empty:
                ax.plot(
                    sub["input_label"],
                    sub["avg_time_ms"],
                    marker=marker,
                    linewidth=2.4,
                    markersize=7,
                    color=color,
                    label=algo,
                )
        ax.set_title("Graph & Routing Algorithms Runtime vs. Graph Size (V, E)", color=NAVY_PRIMARY, fontsize=12, fontweight="bold", pad=10)
        ax.set_xlabel("Graph Size (Vertices V, Edges E)", color=NAVY_PRIMARY, fontsize=10, fontweight="bold")
        ax.set_ylabel("Average Execution Time (ms)", color=NAVY_PRIMARY, fontsize=10, fontweight="bold")
        _apply_clean_axes_style(ax)
        ax.legend(frameon=True, facecolor="#FFFFFF", edgecolor=BORDER_SUBTLE)
        fig.tight_layout()
        p2 = output_dir / "graph_algorithms_runtime.png"
        fig.savefig(p2, dpi=150)
        plt.close(fig)
        saved_paths["graph_runtime"] = p2

    # Chart 3: Knapsack Capacity Scaling O(n * W)
    if not cap_df.empty:
        fig, ax = plt.subplots(figsize=(8.8, 4.5), dpi=150)
        fig.patch.set_facecolor("#FFFFFF")
        sub = cap_df.sort_values("input_size")
        ax.bar(
            sub["input_size"].astype(str),
            sub["avg_time_ms"],
            color=TEAL_ACCENT,
            width=0.52,
        )
        ax.set_title("0/1 Knapsack Runtime vs. Capacity W (Fixed n = 50)", color=NAVY_PRIMARY, fontsize=12, fontweight="bold", pad=10)
        ax.set_xlabel("Vehicle Capacity (W)", color=NAVY_PRIMARY, fontsize=10, fontweight="bold")
        ax.set_ylabel("Average Execution Time (ms)", color=NAVY_PRIMARY, fontsize=10, fontweight="bold")
        _apply_clean_axes_style(ax)
        fig.tight_layout()
        p3 = output_dir / "knapsack_capacity_scaling.png"
        fig.savefig(p3, dpi=150)
        plt.close(fig)
        saved_paths["knapsack_capacity"] = p3

    return saved_paths
