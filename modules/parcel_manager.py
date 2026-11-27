"""Parcel dataset management and Merge Sort prioritization module."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from algorithms.merge_sort import MergeSortResult, merge_sort_parcels
from utils.data_loader import DataValidationError, load_parcels, validate_parcels_df


class ParcelManager:
    """Manages parcel records, CRUD mutations, and Merge Sort prioritization."""

    def __init__(self, parcels_df: pd.DataFrame) -> None:
        self.df = validate_parcels_df(parcels_df)

    @classmethod
    def from_csv(cls, path: Path) -> "ParcelManager":
        """Instantiate ParcelManager from a CSV file path."""
        return cls(load_parcels(path))

    def to_records(self) -> list[dict[str, Any]]:
        """Convert current parcels DataFrame to list of dictionaries."""
        return self.df.to_dict(orient="records")

    def add_parcel(
        self,
        parcel_id: str,
        customer_name: str,
        destination: str,
        weight: int,
        priority: int,
        deadline: int,
        delivery_value: int,
    ) -> None:
        """Add a new parcel record after validating schema and uniqueness."""
        new_row = pd.DataFrame(
            [
                {
                    "parcel_id": parcel_id.strip(),
                    "customer_name": customer_name.strip(),
                    "destination": destination.strip(),
                    "weight": int(weight),
                    "priority": int(priority),
                    "deadline": int(deadline),
                    "delivery_value": int(delivery_value),
                }
            ]
        )
        combined = pd.concat([self.df, new_row], ignore_index=True)
        self.df = validate_parcels_df(combined)

    def update_parcel(
        self,
        parcel_id: str,
        customer_name: str,
        destination: str,
        weight: int,
        priority: int,
        deadline: int,
        delivery_value: int,
    ) -> None:
        """Update an existing parcel identified by parcel_id."""
        mask = self.df["parcel_id"] == parcel_id
        if not mask.any():
            raise DataValidationError(f"Parcel ID '{parcel_id}' not found.")
        updated = self.df.copy()
        updated.loc[
            mask,
            [
                "customer_name",
                "destination",
                "weight",
                "priority",
                "deadline",
                "delivery_value",
            ],
        ] = [
            customer_name.strip(),
            destination.strip(),
            int(weight),
            int(priority),
            int(deadline),
            int(delivery_value),
        ]
        self.df = validate_parcels_df(updated)

    def delete_parcel(self, parcel_id: str) -> None:
        """Delete a parcel by parcel_id."""
        if parcel_id not in set(self.df["parcel_id"]):
            raise DataValidationError(f"Parcel ID '{parcel_id}' not found.")
        remaining = self.df[self.df["parcel_id"] != parcel_id].reset_index(drop=True)
        if remaining.empty:
            raise DataValidationError("Cannot delete the last remaining parcel.")
        self.df = remaining

    def sort_with_merge_sort(self) -> MergeSortResult:
        """Sort current parcels using manual Merge Sort."""
        return merge_sort_parcels(self.to_records())
