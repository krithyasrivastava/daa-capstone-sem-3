"""Unit tests for Nearest Neighbor TSP over Dijkstra metric closure."""

import pytest

from algorithms.nearest_neighbor import nearest_neighbor_tsp


def test_tsp_route_completeness_return_and_path_expansion():
    # Graph where travelling between B and C passes through A or D
    graph = {
        "DEPOT": [("A", 2.0), ("D", 10.0)],
        "A": [("DEPOT", 2.0), ("B", 3.0), ("C", 4.0)],
        "B": [("A", 3.0)],
        "C": [("A", 4.0), ("D", 2.0)],
        "D": [("DEPOT", 10.0), ("C", 2.0)],
    }
    res = nearest_neighbor_tsp(graph, depot="DEPOT", destinations=["D", "B"])

    # Nearest from DEPOT is B (via A: 2+3=5), then B->D (via B->A->C->D: 3+4+2=9), then D->DEPOT (via D->C->A->DEPOT: 2+4+2=8 < 10)
    assert res.tour_stops[0] == "DEPOT"
    assert res.tour_stops[-1] == "DEPOT"
    assert set(res.tour_stops) == {"DEPOT", "B", "D"}
    assert len(res.legs) == 3

    # Verify sum of legs matches total distance and intermediate nodes are expanded
    assert sum(leg.distance for leg in res.legs) == pytest.approx(res.total_distance)
    assert res.total_distance == pytest.approx(5.0 + 9.0 + 8.0)
    assert "A" in res.full_expanded_route
    assert "C" in res.full_expanded_route


def test_tsp_handles_unreachable_and_empty_destinations():
    graph = {
        "DEPOT": [("A", 3.0)],
        "A": [("DEPOT", 3.0)],
        "ISLAND": [],
    }
    res = nearest_neighbor_tsp(graph, depot="DEPOT", destinations=["A", "ISLAND"])
    assert res.tour_stops == ["DEPOT", "A", "DEPOT"]
    assert res.unreachable_nodes == ["ISLAND"]
    assert res.total_distance == pytest.approx(6.0)

    empty_res = nearest_neighbor_tsp(graph, depot="DEPOT", destinations=[])
    assert empty_res.tour_stops == ["DEPOT"]
    assert empty_res.total_distance == 0.0
