"""End-to-end courier optimization coordinator keeping algorithmic stages cleanly separated."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from algorithms.knapsack import KnapsackResult, solve_knapsack
from algorithms.merge_sort import MergeSortResult, merge_sort_parcels
from algorithms.nearest_neighbor import TSPResult, nearest_neighbor_tsp
from modules.graph_manager import GraphManager


@dataclass
class OptimizationPipelineResult:
    """Combined snapshot across the three algorithmic stages."""

    sort_result: MergeSortResult
    knapsack_result: KnapsackResult
    tsp_result: TSPResult
    selected_destinations: list[str]


class RouteOptimizer:
    """Orchestrates Stage 1 (Merge Sort), Stage 2 (0/1 Knapsack), and Stage 3 (Dijkstra + TSP)."""

    def __init__(self, graph_manager: GraphManager, depot_id: str = "LOC01") -> None:
        self.graph_manager = graph_manager
        self.depot_id = depot_id

    def run_pipeline(
        self,
        parcels: list[dict[str, Any]],
        vehicle_capacity: int,
    ) -> OptimizationPipelineResult:
        """Execute each algorithmic stage sequentially and independently."""
        # Stage 1: Establish processing priority order via Merge Sort O(n log n)
        sort_result = merge_sort_parcels(parcels)

        # Stage 2: Select optimal parcel subset under weight capacity via 0/1 Knapsack O(n * W)
        knapsack_result = solve_knapsack(sort_result.sorted_parcels, vehicle_capacity)

        # Stage 3: Plan delivery route across selected destinations via Dijkstra + Nearest Neighbor TSP
        selected_destinations = list(
            dict.fromkeys(str(p["destination"]) for p in knapsack_result.selected_parcels)
        )
        tsp_result = nearest_neighbor_tsp(
            graph=self.graph_manager.adjacency_list,
            depot=self.depot_id,
            destinations=selected_destinations,
        )

        return OptimizationPipelineResult(
            sort_result=sort_result,
            knapsack_result=knapsack_result,
            tsp_result=tsp_result,
            selected_destinations=selected_destinations,
        )
