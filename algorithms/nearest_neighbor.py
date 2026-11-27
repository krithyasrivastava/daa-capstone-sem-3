"""Nearest Neighbor TSP heuristic built over Dijkstra's shortest-path metric closure."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Sequence

from algorithms.dijkstra import AdjacencyList, compute_distance_matrix


@dataclass
class RouteLeg:
    """Single stop-to-stop transition in the courier tour."""

    from_node: str
    to_node: str
    distance: float
    expanded_path: list[str]


@dataclass
class TSPResult:
    """Result container for Nearest Neighbor TSP route planning."""

    depot: str
    tour_stops: list[str]
    legs: list[RouteLeg]
    full_expanded_route: list[str]
    total_distance: float
    unreachable_nodes: list[str] = field(default_factory=list)
    distance_matrix: dict[str, dict[str, float]] = field(default_factory=dict)
    dijkstra_time: float = 0.0
    tsp_time: float = 0.0
    execution_time: float = 0.0


def nearest_neighbor_tsp(
    graph: AdjacencyList,
    depot: str,
    destinations: Sequence[str],
) -> TSPResult:
    """Compute an approximate TSP tour using Nearest Neighbor on shortest-path closure.

    Steps:
        1. Compute shortest paths among {depot} U destinations via Dijkstra.
        2. Filter out unreachable destinations (reported explicitly).
        3. Greedily visit the closest unvisited destination from current stop.
        4. Return to depot and expand each leg into its physical graph path.

    Note:
        Nearest Neighbor is a greedy O(k^2) heuristic and does not guarantee the
        globally optimal TSP tour.
    """
    if depot not in graph:
        raise KeyError(f"Depot '{depot}' does not exist in graph.")

    # Preserve unique destinations excluding the depot itself
    unique_targets = [
        d for d in dict.fromkeys(destinations) if d != depot
    ]

    if not unique_targets:
        return TSPResult(
            depot=depot,
            tour_stops=[depot],
            legs=[],
            full_expanded_route=[depot],
            total_distance=0.0,
            unreachable_nodes=[],
            distance_matrix={depot: {depot: 0.0}},
            dijkstra_time=0.0,
            tsp_time=0.0,
            execution_time=0.0,
        )

    valid_targets = [d for d in unique_targets if d in graph]
    missing_targets = [d for d in unique_targets if d not in graph]

    stops_for_closure = [depot] + valid_targets
    dist_matrix, path_matrix, dijkstra_elapsed = compute_distance_matrix(
        graph, stops_for_closure
    )

    unreachable: list[str] = list(missing_targets)
    reachable_targets: list[str] = []
    for target in valid_targets:
        if dist_matrix[depot].get(target, float("inf")) == float("inf"):
            unreachable.append(target)
        else:
            reachable_targets.append(target)

    if not reachable_targets:
        return TSPResult(
            depot=depot,
            tour_stops=[depot],
            legs=[],
            full_expanded_route=[depot],
            total_distance=0.0,
            unreachable_nodes=unreachable,
            distance_matrix=dist_matrix,
            dijkstra_time=dijkstra_elapsed,
            tsp_time=0.0,
            execution_time=dijkstra_elapsed,
        )

    start_tsp = time.perf_counter()

    unvisited: set[str] = set(reachable_targets)
    tour_stops: list[str] = [depot]
    current = depot

    while unvisited:
        # Pick nearest unvisited stop; tie-break deterministically by node ID
        next_stop = min(
            unvisited,
            key=lambda candidate: (dist_matrix[current][candidate], candidate),
        )
        tour_stops.append(next_stop)
        unvisited.remove(next_stop)
        current = next_stop

    # Return to depot
    tour_stops.append(depot)

    legs: list[RouteLeg] = []
    full_expanded_route: list[str] = [depot]
    total_distance = 0.0

    for idx in range(len(tour_stops) - 1):
        u = tour_stops[idx]
        v = tour_stops[idx + 1]
        leg_dist = dist_matrix[u][v]
        leg_path = list(path_matrix[u][v])
        legs.append(
            RouteLeg(
                from_node=u,
                to_node=v,
                distance=round(leg_dist, 4),
                expanded_path=leg_path,
            )
        )
        total_distance += leg_dist
        if len(leg_path) > 1:
            full_expanded_route.extend(leg_path[1:])

    tsp_elapsed = time.perf_counter() - start_tsp

    return TSPResult(
        depot=depot,
        tour_stops=tour_stops,
        legs=legs,
        full_expanded_route=full_expanded_route,
        total_distance=round(total_distance, 4),
        unreachable_nodes=unreachable,
        distance_matrix=dist_matrix,
        dijkstra_time=dijkstra_elapsed,
        tsp_time=tsp_elapsed,
        execution_time=dijkstra_elapsed + tsp_elapsed,
    )
