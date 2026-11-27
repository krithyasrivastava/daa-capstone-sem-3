"""Manual Dijkstra's Shortest Path algorithm using an adjacency list and min-heap."""

from __future__ import annotations

import heapq
import time
from typing import Mapping, Sequence


AdjacencyList = Mapping[str, Sequence[tuple[str, float]]]


def _validate_graph(graph: AdjacencyList) -> None:
    """Validate that all edge weights are non-negative."""
    for u, neighbors in graph.items():
        for v, weight in neighbors:
            if weight < 0:
                raise ValueError(
                    f"Dijkstra requires non-negative edge weights; got ({u} -> {v}: {weight})."
                )


def dijkstra_all(
    graph: AdjacencyList,
    source: str,
) -> tuple[dict[str, float], dict[str, str | None], float]:
    """Compute shortest paths from source to all vertices in O((V + E) log V).

    Args:
        graph: Weighted adjacency list mapping vertex -> list of (neighbor, weight).
        source: Starting vertex ID.

    Returns:
        Tuple of (distances, predecessors, execution_time).

    Raises:
        KeyError: If source vertex is not in the graph.
        ValueError: If any edge has negative weight.
    """
    if source not in graph:
        raise KeyError(f"Source node '{source}' does not exist in graph.")

    _validate_graph(graph)

    # Ensure every referenced target vertex also appears in distances/predecessors
    all_nodes: set[str] = set(graph.keys())
    for neighbors in graph.values():
        for neighbor, _ in neighbors:
            all_nodes.add(neighbor)

    start = time.perf_counter()

    distances: dict[str, float] = {node: float("inf") for node in all_nodes}
    predecessors: dict[str, str | None] = {node: None for node in all_nodes}
    distances[source] = 0.0

    # Min-heap entries: (current_distance, node_id)
    pq: list[tuple[float, str]] = [(0.0, source)]
    visited: set[str] = set()

    while pq:
        curr_dist, u = heapq.heappop(pq)
        if u in visited:
            continue
        visited.add(u)

        if curr_dist > distances[u]:
            continue

        for v, weight in graph.get(u, ()):
            if v in visited:
                continue
            new_dist = curr_dist + float(weight)
            if new_dist < distances[v]:
                distances[v] = new_dist
                predecessors[v] = u
                heapq.heappush(pq, (new_dist, v))

    elapsed = time.perf_counter() - start
    return distances, predecessors, elapsed


def reconstruct_path(
    predecessors: Mapping[str, str | None],
    source: str,
    target: str,
) -> list[str]:
    """Reconstruct path from source to target using Dijkstra's predecessor map."""
    if source == target:
        return [source] if source in predecessors else []

    if target not in predecessors or predecessors[target] is None:
        return []

    path: list[str] = []
    curr: str | None = target
    seen: set[str] = set()
    while curr is not None:
        if curr in seen:
            return []
        seen.add(curr)
        path.append(curr)
        if curr == source:
            break
        curr = predecessors.get(curr)

    if not path or path[-1] != source:
        return []

    path.reverse()
    return path


def dijkstra_path(
    graph: AdjacencyList,
    source: str,
    target: str,
) -> tuple[list[str], float, float]:
    """Compute shortest path and distance between source and target.

    Returns:
        Tuple of (path_nodes, distance, execution_time).
        If target is unreachable or missing, returns ([], float('inf'), elapsed).
    """
    if source not in graph:
        raise KeyError(f"Source node '{source}' does not exist in graph.")

    distances, predecessors, elapsed = dijkstra_all(graph, source)
    if target not in distances or distances[target] == float("inf"):
        return [], float("inf"), elapsed

    path = reconstruct_path(predecessors, source, target)
    return path, round(distances[target], 4), elapsed


def compute_distance_matrix(
    graph: AdjacencyList,
    nodes: Sequence[str],
) -> tuple[dict[str, dict[str, float]], dict[str, dict[str, list[str]]], float]:
    """Compute metric closure (all-pairs shortest distances & paths) among selected nodes."""
    unique_nodes = list(dict.fromkeys(nodes))
    dist_matrix: dict[str, dict[str, float]] = {}
    path_matrix: dict[str, dict[str, list[str]]] = {}
    total_time = 0.0

    for u in unique_nodes:
        distances, predecessors, elapsed = dijkstra_all(graph, u)
        total_time += elapsed
        dist_matrix[u] = {}
        path_matrix[u] = {}
        for v in unique_nodes:
            d = distances.get(v, float("inf"))
            dist_matrix[u][v] = round(d, 4) if d != float("inf") else float("inf")
            path_matrix[u][v] = (
                reconstruct_path(predecessors, u, v) if d != float("inf") else []
            )

    return dist_matrix, path_matrix, total_time
