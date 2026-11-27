"""Empirical performance benchmarking module using time.perf_counter()."""

from __future__ import annotations

import random
import time
from pathlib import Path
from typing import Any

import pandas as pd

from algorithms.dijkstra import dijkstra_all
from algorithms.knapsack import solve_knapsack
from algorithms.merge_sort import merge_sort
from algorithms.nearest_neighbor import nearest_neighbor_tsp
from utils.visualization import generate_runtime_charts


def _generate_synthetic_parcels(n: int, seed: int = 42) -> list[dict[str, Any]]:
    """Generate deterministic synthetic parcel list outside timed sections."""
    rng = random.Random(seed + n)
    destinations = [f"LOC{i:02d}" for i in range(2, 15)]
    parcels: list[dict[str, Any]] = []
    for idx in range(1, n + 1):
        parcels.append(
            {
                "parcel_id": f"P{idx:04d}",
                "customer_name": f"Customer {idx}",
                "destination": rng.choice(destinations),
                "weight": rng.randint(2, 20),
                "priority": rng.randint(1, 5),
                "deadline": rng.choice([2, 4, 6, 8, 12, 16, 24, 36, 48]),
                "delivery_value": rng.randint(150, 950),
            }
        )
    return parcels


def _generate_connected_graph(
    num_vertices: int,
    num_edges: int,
    seed: int = 42,
) -> tuple[dict[str, list[tuple[str, float]]], str, list[str]]:
    """Generate a connected undirected weighted graph and target stops outside timing."""
    rng = random.Random(seed + num_vertices * 100 + num_edges)
    nodes = [f"N{i:03d}" for i in range(num_vertices)]
    adj: dict[str, list[tuple[str, float]]] = {u: [] for u in nodes}
    existing_edges: set[tuple[str, str]] = set()

    # Spanning tree backbone to guarantee connectivity
    for i in range(1, num_vertices):
        parent = nodes[rng.randint(0, i - 1)]
        child = nodes[i]
        w = round(rng.uniform(1.5, 20.0), 2)
        adj[parent].append((child, w))
        adj[child].append((parent, w))
        existing_edges.add((min(parent, child), max(parent, child)))

    max_possible = num_vertices * (num_vertices - 1) // 2
    target_edges = min(num_edges, max_possible)
    attempts = 0
    while len(existing_edges) < target_edges and attempts < target_edges * 10:
        attempts += 1
        u = rng.choice(nodes)
        v = rng.choice(nodes)
        if u == v:
            continue
        key = (min(u, v), max(u, v))
        if key in existing_edges:
            continue
        w = round(rng.uniform(1.5, 20.0), 2)
        adj[u].append((v, w))
        adj[v].append((u, w))
        existing_edges.add(key)

    depot = nodes[0]
    num_stops = min(15, max(3, num_vertices // 2))
    stops = rng.sample(nodes[1:], k=min(num_stops, len(nodes) - 1))
    return adj, depot, stops


def run_benchmarks(
    parcel_sizes: list[int] | None = None,
    graph_configs: list[tuple[int, int]] | None = None,
    knapsack_capacities: list[int] | None = None,
    trials: int = 5,
    output_csv: Path | None = None,
    charts_dir: Path | None = None,
) -> tuple[pd.DataFrame, dict[str, Path]]:
    """Run controlled multi-trial benchmarks across parcel and graph algorithm suites."""
    if parcel_sizes is None:
        parcel_sizes = [10, 50, 100, 500, 1000]
    if graph_configs is None:
        graph_configs = [(10, 22), (25, 65), (50, 150), (100, 350), (200, 800)]
    if knapsack_capacities is None:
        knapsack_capacities = [25, 50, 100, 250, 500]

    records: list[dict[str, Any]] = []
    fixed_knapsack_capacity = 100

    # Suite 1: Parcel algorithms (Merge Sort and 0/1 Knapsack) across n
    for n in parcel_sizes:
        dataset = _generate_synthetic_parcels(n)

        ms_times: list[float] = []
        ks_times: list[float] = []
        for _ in range(trials):
            t0 = time.perf_counter()
            merge_sort(dataset)
            ms_times.append(time.perf_counter() - t0)

            t1 = time.perf_counter()
            solve_knapsack(dataset, fixed_knapsack_capacity)
            ks_times.append(time.perf_counter() - t1)

        records.append(
            {
                "suite": "parcel_algorithms",
                "algorithm": "Merge Sort",
                "input_size": n,
                "input_label": f"n={n}",
                "parameter": "sorting",
                "trials": trials,
                "avg_time_sec": sum(ms_times) / trials,
                "avg_time_ms": (sum(ms_times) / trials) * 1000.0,
                "min_time_ms": min(ms_times) * 1000.0,
                "max_time_ms": max(ms_times) * 1000.0,
                "theoretical_complexity": "O(n log n)",
            }
        )
        records.append(
            {
                "suite": "parcel_algorithms",
                "algorithm": f"0/1 Knapsack (W={fixed_knapsack_capacity})",
                "input_size": n,
                "input_label": f"n={n}",
                "parameter": f"W={fixed_knapsack_capacity}",
                "trials": trials,
                "avg_time_sec": sum(ks_times) / trials,
                "avg_time_ms": (sum(ks_times) / trials) * 1000.0,
                "min_time_ms": min(ks_times) * 1000.0,
                "max_time_ms": max(ks_times) * 1000.0,
                "theoretical_complexity": "O(n * W)",
            }
        )

    # Suite 2: Knapsack capacity scaling at fixed n=50
    fixed_dataset = _generate_synthetic_parcels(50, seed=99)
    for cap in knapsack_capacities:
        cap_times: list[float] = []
        for _ in range(trials):
            t0 = time.perf_counter()
            solve_knapsack(fixed_dataset, cap)
            cap_times.append(time.perf_counter() - t0)
        records.append(
            {
                "suite": "knapsack_capacity",
                "algorithm": "0/1 Knapsack (n=50)",
                "input_size": cap,
                "input_label": f"W={cap}",
                "parameter": "n=50",
                "trials": trials,
                "avg_time_sec": sum(cap_times) / trials,
                "avg_time_ms": (sum(cap_times) / trials) * 1000.0,
                "min_time_ms": min(cap_times) * 1000.0,
                "max_time_ms": max(cap_times) * 1000.0,
                "theoretical_complexity": "O(n * W)",
            }
        )

    # Suite 3: Graph algorithms across (V, E)
    for v_count, e_count in graph_configs:
        graph, depot, stops = _generate_connected_graph(v_count, e_count)
        dijk_times: list[float] = []
        tsp_times: list[float] = []

        for _ in range(trials):
            t0 = time.perf_counter()
            dijkstra_all(graph, depot)
            dijk_times.append(time.perf_counter() - t0)

            t1 = time.perf_counter()
            nearest_neighbor_tsp(graph, depot, stops)
            tsp_times.append(time.perf_counter() - t1)

        records.append(
            {
                "suite": "graph_algorithms",
                "algorithm": "Dijkstra Shortest Path",
                "input_size": v_count,
                "input_label": f"V={v_count}, E={e_count}",
                "parameter": f"E={e_count}",
                "trials": trials,
                "avg_time_sec": sum(dijk_times) / trials,
                "avg_time_ms": (sum(dijk_times) / trials) * 1000.0,
                "min_time_ms": min(dijk_times) * 1000.0,
                "max_time_ms": max(dijk_times) * 1000.0,
                "theoretical_complexity": "O((V + E) log V)",
            }
        )
        records.append(
            {
                "suite": "graph_algorithms",
                "algorithm": "Nearest Neighbor TSP",
                "input_size": v_count,
                "input_label": f"V={v_count}, E={e_count}",
                "parameter": f"k={len(stops)} stops",
                "trials": trials,
                "avg_time_sec": sum(tsp_times) / trials,
                "avg_time_ms": (sum(tsp_times) / trials) * 1000.0,
                "min_time_ms": min(tsp_times) * 1000.0,
                "max_time_ms": max(tsp_times) * 1000.0,
                "theoretical_complexity": "O(k * (V + E) log V + k^2)",
            }
        )

    df = pd.DataFrame(records)
    if output_csv is not None:
        output_csv.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_csv, index=False)

    saved_charts: dict[str, Path] = {}
    if charts_dir is not None:
        saved_charts = generate_runtime_charts(df, charts_dir)

    return df, saved_charts
