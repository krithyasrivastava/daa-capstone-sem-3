"""Manual Merge Sort implementation for parcel prioritization.

Sorting priority hierarchy:
1. Delivery deadline (ascending: earliest deadline first)
2. Priority level (descending: highest priority first)
3. Parcel ID (ascending: deterministic tie-breaker)
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any


@dataclass
class MergeSortResult:
    """Result container for Merge Sort execution and metrics."""

    sorted_parcels: list[dict[str, Any]]
    comparisons: int
    execution_time: float


def _parcel_sort_key(parcel: dict[str, Any]) -> tuple[float, float, str]:
    """Return comparison tuple preserving deadline asc, priority desc, parcel_id asc."""
    deadline = float(parcel["deadline"])
    priority = float(parcel["priority"])
    parcel_id = str(parcel["parcel_id"])
    return (deadline, -priority, parcel_id)


def _should_come_first(left_item: dict[str, Any], right_item: dict[str, Any]) -> bool:
    """Compare two parcels explicitly without relying on built-in sort helpers."""
    left_deadline = float(left_item["deadline"])
    right_deadline = float(right_item["deadline"])
    if left_deadline != right_deadline:
        return left_deadline < right_deadline

    left_priority = float(left_item["priority"])
    right_priority = float(right_item["priority"])
    if left_priority != right_priority:
        return left_priority > right_priority

    return str(left_item["parcel_id"]) <= str(right_item["parcel_id"])


def _merge(
    left: list[dict[str, Any]],
    right: list[dict[str, Any]],
    counter: list[int],
) -> list[dict[str, Any]]:
    """Merge two sorted parcel lists in linear time O(n1 + n2)."""
    merged: list[dict[str, Any]] = []
    i = 0
    j = 0
    len_left = len(left)
    len_right = len(right)

    while i < len_left and j < len_right:
        counter[0] += 1
        if _should_come_first(left[i], right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    while i < len_left:
        merged.append(left[i])
        i += 1

    while j < len_right:
        merged.append(right[j])
        j += 1

    return merged


def _merge_sort_recursive(
    items: list[dict[str, Any]],
    counter: list[int],
) -> list[dict[str, Any]]:
    """Recursive divide-and-conquer Merge Sort: T(n) = 2T(n/2) + O(n) = O(n log n)."""
    n = len(items)
    if n <= 1:
        return list(items)

    mid = n // 2
    left_half = _merge_sort_recursive(items[:mid], counter)
    right_half = _merge_sort_recursive(items[mid:], counter)
    return _merge(left_half, right_half, counter)


def merge_sort(parcels: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sort a list of parcel dictionaries using manual Merge Sort.

    Args:
        parcels: List of parcel dictionaries containing at least
            'parcel_id', 'priority', and 'deadline'.

    Returns:
        New list of parcel dictionaries sorted by deadline (asc),
        priority (desc), and parcel_id (asc).
    """
    if not parcels:
        return []
    counter = [0]
    return _merge_sort_recursive([dict(p) for p in parcels], counter)


def merge_sort_parcels(parcels: list[dict[str, Any]]) -> MergeSortResult:
    """Sort parcels using manual Merge Sort and record runtime & comparison count."""
    items = [dict(p) for p in parcels]
    counter = [0]

    start = time.perf_counter()
    sorted_items = _merge_sort_recursive(items, counter) if items else []
    elapsed = time.perf_counter() - start

    return MergeSortResult(
        sorted_parcels=sorted_items,
        comparisons=counter[0],
        execution_time=elapsed,
    )
