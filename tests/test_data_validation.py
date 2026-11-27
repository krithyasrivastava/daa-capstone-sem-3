"""Unit tests for CSV validation, empty datasets, and sample dataset integrity."""

import io
from pathlib import Path

import pytest

from utils.data_loader import (
    DataValidationError,
    load_locations,
    load_parcels,
    load_routes,
)


def test_default_datasets_are_valid():
    root = Path(__file__).resolve().parent.parent
    parcels = load_parcels(root / "data" / "parcels.csv")
    locations = load_locations(root / "data" / "locations.csv")
    routes = load_routes(root / "data" / "routes.csv")

    assert len(parcels) >= 30
    assert len(locations) >= 12
    assert len(routes) >= 25


def test_empty_and_malformed_csv_rejected():
    empty_stream = io.StringIO("")
    with pytest.raises(DataValidationError):
        load_parcels(empty_stream)

    missing_cols = io.StringIO("parcel_id,customer_name\nP001,Alice\n")
    with pytest.raises(DataValidationError):
        load_parcels(missing_cols)

    negative_weight = io.StringIO(
        "parcel_id,customer_name,destination,weight,priority,deadline,delivery_value\n"
        "P001,Alice,LOC02,-5,3,10,200\n"
    )
    with pytest.raises(DataValidationError):
        load_parcels(negative_weight)
