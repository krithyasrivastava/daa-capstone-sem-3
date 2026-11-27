"""Unit tests for manual Merge Sort parcel prioritization."""

from algorithms.merge_sort import merge_sort, merge_sort_parcels


def test_merge_sort_orders_by_deadline_priority_and_id():
    parcels = [
        {"parcel_id": "P004", "priority": 5, "deadline": 12},
        {"parcel_id": "P002", "priority": 3, "deadline": 4},
        {"parcel_id": "P003", "priority": 5, "deadline": 4},
        {"parcel_id": "P001", "priority": 5, "deadline": 4},
        {"parcel_id": "P005", "priority": 1, "deadline": 24},
    ]
    sorted_list = merge_sort(parcels)
    assert [p["parcel_id"] for p in sorted_list] == [
        "P001",  # deadline 4, priority 5, id P001
        "P003",  # deadline 4, priority 5, id P003
        "P002",  # deadline 4, priority 3
        "P004",  # deadline 12, priority 5
        "P005",  # deadline 24, priority 1
    ]


def test_merge_sort_edge_cases():
    assert merge_sort([]) == []

    single = [{"parcel_id": "P001", "priority": 4, "deadline": 6}]
    assert merge_sort(single) == single

    reverse_sorted = [
        {"parcel_id": "P003", "priority": 1, "deadline": 24},
        {"parcel_id": "P002", "priority": 3, "deadline": 12},
        {"parcel_id": "P001", "priority": 5, "deadline": 2},
    ]
    res = merge_sort_parcels(reverse_sorted)
    assert [p["parcel_id"] for p in res.sorted_parcels] == ["P001", "P002", "P003"]
    assert res.comparisons > 0
    assert res.execution_time >= 0.0
