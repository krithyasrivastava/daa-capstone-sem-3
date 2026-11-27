"""Manual 0/1 Knapsack Dynamic Programming implementation for optimal parcel loading."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any


@dataclass
class KnapsackResult:
    """Result container for 0/1 Knapsack optimization."""

    dp_table: list[list[int]]
    selected_parcels: list[dict[str, Any]]
    rejected_parcels: list[dict[str, Any]]
    selected_ids: list[str]
    rejected_ids: list[str]
    total_weight: int
    remaining_capacity: int
    max_value: int
    capacity: int
    execution_time: float


def solve_knapsack(
    parcels: list[dict[str, Any]],
    capacity: int,
) -> KnapsackResult:
    """Solve 0/1 Knapsack using bottom-up 2D Dynamic Programming in O(n * W).

    Each parcel i (1..n) has integer weight w_i and delivery value v_i.
    State transition:
        dp[i][w] = dp[i - 1][w] if w_i > w
        dp[i][w] = max(dp[i - 1][w], v_i + dp[i - 1][w - w_i]) otherwise

    Args:
        parcels: List of parcel dicts with 'parcel_id', 'weight', and 'delivery_value'.
        capacity: Non-negative integer vehicle capacity.

    Returns:
        KnapsackResult with full DP table, reconstructed selections, and metrics.

    Raises:
        ValueError: If capacity is negative or any parcel has negative weight/value.
    """
    cap = int(capacity)
    if cap < 0:
        raise ValueError("Vehicle capacity must be non-negative.")

    items = [dict(p) for p in parcels]
    n = len(items)

    weights: list[int] = []
    values: list[int] = []
    for item in items:
        w = int(round(float(item["weight"])))
        v = int(round(float(item["delivery_value"])))
        if w < 0 or v < 0:
            raise ValueError(
                f"Parcel {item.get('parcel_id', '?')} has negative weight or value."
            )
        weights.append(w)
        values.append(v)

    start = time.perf_counter()

    # Build (n + 1) x (cap + 1) DP table initialized to 0
    dp: list[list[int]] = [[0] * (cap + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        w_i = weights[i - 1]
        v_i = values[i - 1]
        prev_row = dp[i - 1]
        curr_row = dp[i]
        for w in range(cap + 1):
            if w_i <= w:
                include_val = v_i + prev_row[w - w_i]
                exclude_val = prev_row[w]
                curr_row[w] = include_val if include_val > exclude_val else exclude_val
            else:
                curr_row[w] = prev_row[w]

    # Reconstruct selected and rejected parcels from DP table
    selected_indices: set[int] = set()
    rem_w = cap
    for i in range(n, 0, -1):
        if dp[i][rem_w] != dp[i - 1][rem_w]:
            idx = i - 1
            selected_indices.add(idx)
            rem_w -= weights[idx]

    elapsed = time.perf_counter() - start

    selected_parcels: list[dict[str, Any]] = []
    rejected_parcels: list[dict[str, Any]] = []
    total_weight = 0

    for idx, item in enumerate(items):
        if idx in selected_indices:
            selected_parcels.append(item)
            total_weight += weights[idx]
        else:
            rejected_parcels.append(item)

    return KnapsackResult(
        dp_table=dp,
        selected_parcels=selected_parcels,
        rejected_parcels=rejected_parcels,
        selected_ids=[str(p["parcel_id"]) for p in selected_parcels],
        rejected_ids=[str(p["parcel_id"]) for p in rejected_parcels],
        total_weight=total_weight,
        remaining_capacity=cap - total_weight,
        max_value=dp[n][cap] if n > 0 else 0,
        capacity=cap,
        execution_time=elapsed,
    )
