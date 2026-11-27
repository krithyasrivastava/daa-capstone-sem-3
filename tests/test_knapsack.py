"""Unit tests for 0/1 Knapsack Dynamic Programming package selection."""

import pytest

from algorithms.knapsack import solve_knapsack


def test_knapsack_small_optimal_example():
    # Classic 0/1 Knapsack optimality check:
    # Capacity = 50 -> items B (20, 100) + C (30, 120) = value 220 (beats A+B=160, A+C=180)
    parcels = [
        {"parcel_id": "A", "weight": 10, "delivery_value": 60},
        {"parcel_id": "B", "weight": 20, "delivery_value": 100},
        {"parcel_id": "C", "weight": 30, "delivery_value": 120},
    ]
    res = solve_knapsack(parcels, capacity=50)
    assert res.max_value == 220
    assert res.total_weight == 50
    assert res.remaining_capacity == 0
    assert set(res.selected_ids) == {"B", "C"}
    assert res.rejected_ids == ["A"]


def test_knapsack_capacity_constraint_and_edge_cases():
    parcels = [
        {"parcel_id": "P1", "weight": 15, "delivery_value": 300},
        {"parcel_id": "P2", "weight": 25, "delivery_value": 450},
        {"parcel_id": "P3", "weight": 10, "delivery_value": 200},
    ]
    res = solve_knapsack(parcels, capacity=25)
    assert res.total_weight <= 25
    assert res.max_value == 500  # P1 + P3 (weight 25, value 500) > P2 (weight 25, value 450)
    assert set(res.selected_ids) == {"P1", "P3"}

    # Zero capacity
    zero_res = solve_knapsack(parcels, capacity=0)
    assert zero_res.max_value == 0
    assert zero_res.selected_ids == []
    assert len(zero_res.rejected_ids) == 3

    # Empty parcel list
    empty_res = solve_knapsack([], capacity=50)
    assert empty_res.max_value == 0
    assert empty_res.total_weight == 0
    assert empty_res.remaining_capacity == 50

    # Heavy parcel exceeding capacity
    heavy_res = solve_knapsack([{"parcel_id": "H1", "weight": 80, "delivery_value": 999}], capacity=40)
    assert heavy_res.selected_ids == []
    assert heavy_res.max_value == 0

    with pytest.raises(ValueError):
        solve_knapsack(parcels, capacity=-5)
