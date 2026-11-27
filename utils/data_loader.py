"""CSV loading and schema validation utilities for parcels, locations, and routes."""

from __future__ import annotations

from pathlib import Path
from typing import IO, Union

import pandas as pd

PARCEL_REQUIRED_COLUMNS = [
    "parcel_id",
    "customer_name",
    "destination",
    "weight",
    "priority",
    "deadline",
    "delivery_value",
]

LOCATION_REQUIRED_COLUMNS = [
    "location_id",
    "location_name",
    "latitude",
    "longitude",
]

ROUTE_REQUIRED_COLUMNS = [
    "source",
    "destination",
    "distance",
]


class DataValidationError(ValueError):
    """Raised when an uploaded or local CSV dataset fails schema/domain validation."""


def _read_csv_source(source: Union[str, Path, IO[bytes], IO[str]]) -> pd.DataFrame:
    """Read CSV safely from path or file-like stream."""
    try:
        if hasattr(source, "seek"):
            source.seek(0)
        df = pd.read_csv(source)
    except pd.errors.EmptyDataError as exc:
        raise DataValidationError("CSV file is empty.") from exc
    except Exception as exc:
        raise DataValidationError(f"Failed to parse CSV: {exc}") from exc

    if df.empty:
        raise DataValidationError("Dataset contains no rows.")
    df.columns = [str(col).strip() for col in df.columns]
    return df


def _check_missing_columns(df: pd.DataFrame, required: list[str], label: str) -> None:
    """Ensure all required columns exist in DataFrame."""
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise DataValidationError(
            f"{label} dataset is missing required columns: {', '.join(missing)}"
        )


def validate_parcels_df(df: pd.DataFrame) -> pd.DataFrame:
    """Validate and normalize parcels DataFrame."""
    _check_missing_columns(df, PARCEL_REQUIRED_COLUMNS, "Parcels")
    cleaned = df[PARCEL_REQUIRED_COLUMNS].copy()

    for text_col in ["parcel_id", "customer_name", "destination"]:
        if cleaned[text_col].isna().any():
            raise DataValidationError(f"Column '{text_col}' contains missing values.")
        cleaned[text_col] = cleaned[text_col].astype(str).str.strip()
        if (cleaned[text_col] == "").any():
            raise DataValidationError(f"Column '{text_col}' contains blank values.")

    if cleaned["parcel_id"].duplicated().any():
        dupes = cleaned[cleaned["parcel_id"].duplicated()]["parcel_id"].tolist()
        raise DataValidationError(f"Duplicate parcel_id(s) found: {', '.join(dupes[:5])}")

    for num_col in ["weight", "priority", "deadline", "delivery_value"]:
        cleaned[num_col] = pd.to_numeric(cleaned[num_col], errors="coerce")
        if cleaned[num_col].isna().any():
            raise DataValidationError(f"Column '{num_col}' must contain valid numbers.")

    if (cleaned["weight"] <= 0).any():
        raise DataValidationError("Parcel weight must be strictly positive (> 0).")
    if (cleaned["priority"] < 1).any() or (cleaned["priority"] > 5).any():
        raise DataValidationError("Parcel priority must be between 1 and 5.")
    if (cleaned["deadline"] <= 0).any():
        raise DataValidationError("Delivery deadline (hours) must be positive (> 0).")
    if (cleaned["delivery_value"] < 0).any():
        raise DataValidationError("Delivery value must be non-negative (>= 0).")

    cleaned["weight"] = cleaned["weight"].round().astype(int)
    cleaned["priority"] = cleaned["priority"].round().astype(int)
    cleaned["deadline"] = cleaned["deadline"].round().astype(int)
    cleaned["delivery_value"] = cleaned["delivery_value"].round().astype(int)
    return cleaned.reset_index(drop=True)


def validate_locations_df(df: pd.DataFrame) -> pd.DataFrame:
    """Validate and normalize locations DataFrame."""
    _check_missing_columns(df, LOCATION_REQUIRED_COLUMNS, "Locations")
    cleaned = df[LOCATION_REQUIRED_COLUMNS].copy()

    for text_col in ["location_id", "location_name"]:
        if cleaned[text_col].isna().any():
            raise DataValidationError(f"Column '{text_col}' contains missing values.")
        cleaned[text_col] = cleaned[text_col].astype(str).str.strip()
        if (cleaned[text_col] == "").any():
            raise DataValidationError(f"Column '{text_col}' contains blank values.")

    if cleaned["location_id"].duplicated().any():
        raise DataValidationError("Duplicate location_id values found.")

    for coord in ["latitude", "longitude"]:
        cleaned[coord] = pd.to_numeric(cleaned[coord], errors="coerce")
        if cleaned[coord].isna().any():
            raise DataValidationError(f"Column '{coord}' must contain numeric coordinates.")

    return cleaned.reset_index(drop=True)


def validate_routes_df(df: pd.DataFrame) -> pd.DataFrame:
    """Validate and normalize routes DataFrame."""
    _check_missing_columns(df, ROUTE_REQUIRED_COLUMNS, "Routes")
    cleaned = df[ROUTE_REQUIRED_COLUMNS].copy()

    for text_col in ["source", "destination"]:
        if cleaned[text_col].isna().any():
            raise DataValidationError(f"Column '{text_col}' contains missing values.")
        cleaned[text_col] = cleaned[text_col].astype(str).str.strip()

    cleaned["distance"] = pd.to_numeric(cleaned["distance"], errors="coerce")
    if cleaned["distance"].isna().any():
        raise DataValidationError("Route distance must be numeric.")
    if (cleaned["distance"] <= 0).any():
        raise DataValidationError("Route distance must be strictly positive (> 0).")

    cleaned["distance"] = cleaned["distance"].astype(float).round(3)
    return cleaned.reset_index(drop=True)


def load_parcels(source: Union[str, Path, IO[bytes], IO[str]]) -> pd.DataFrame:
    """Load and validate parcels CSV."""
    return validate_parcels_df(_read_csv_source(source))


def load_locations(source: Union[str, Path, IO[bytes], IO[str]]) -> pd.DataFrame:
    """Load and validate locations CSV."""
    return validate_locations_df(_read_csv_source(source))


def load_routes(source: Union[str, Path, IO[bytes], IO[str]]) -> pd.DataFrame:
    """Load and validate routes CSV."""
    return validate_routes_df(_read_csv_source(source))
