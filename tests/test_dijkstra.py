"""Unit tests for manual Dijkstra shortest-path implementation."""

import pytest

from algorithms.dijkstra import dijkstra_all, dijkstra_path


def _sample_graph():
    return {
        "A": [("B", 4.0), ("C", 2.0)],
        "B": [("A", 4.0), ("C", 1.0), ("D", 5.0)],
        "C": [("A", 2.0), ("B", 1.0), ("D", 8.0), ("E", 10.0)],
        "D": [("B", 5.0), ("C", 8.0), ("E", 2.0)],
        "E": [("C", 10.0), ("D", 2.0)],
        "Z": [],  # Unreachable isolated vertex
    }


def test_dijkstra_shortest_path_correctness():
    graph = _sample_graph()
    path, dist, _ = dijkstra_path(graph, "A", "E")
    # Optimal: A -> C (2) -> B (1) -> D (5) -> E (2) = 10.0
    assert path == ["A", "C", "B", "D", "E"]
    assert dist == pytest.approx(10.0)


def test_dijkstra_all_and_unreachable_nodes():
    graph = _sample_graph()
    distances, _, _ = dijkstra_all(graph, "A")
    assert distances["A"] == 0.0
    assert distances["B"] == pytest.approx(3.0)
    assert distances["Z"] == float("inf")

    path_z, dist_z, _ = dijkstra_path(graph, "A", "Z")
    assert path_z == []
    assert dist_z == float("inf")


def test_dijkstra_invalid_inputs():
    graph = _sample_graph()
    with pytest.raises(KeyError):
        dijkstra_all(graph, "MISSING")

    bad_graph = {"A": [("B", -2.0)], "B": [("A", -2.0)]}
    with pytest.raises(ValueError):
        dijkstra_all(bad_graph, "A")
