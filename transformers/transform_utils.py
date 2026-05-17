"""Shared dataframe transformation helpers."""

from pathlib import Path
import logging
import re

import pandas as pd

from config.settings import BASE_DIR


logger = logging.getLogger(__name__)


def get_processed_data_dir() -> Path:
    """Return the processed data directory and ensure that it exists."""
    logger.info("Starting get_processed_data_dir")
    try:
        processed_data_dir = BASE_DIR / "data" / "processed"
        processed_data_dir.mkdir(parents=True, exist_ok=True)
        logger.info("Finished get_processed_data_dir")
        return processed_data_dir
    except Exception as e:
        logger.error(f"Error in get_processed_data_dir: {e}")
        raise


def to_snake_case(value: str) -> str:
    """Convert a string value to snake_case."""
    logger.info("Starting to_snake_case")
    try:
        normalized_value = re.sub(r"[^0-9a-zA-Z]+", "_", value.strip())
        snake_case_value = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", normalized_value)
        cleaned_value = snake_case_value.strip("_").lower()
        logger.info("Finished to_snake_case")
        return cleaned_value
    except Exception as e:
        logger.error(f"Error in to_snake_case: {e}")
        raise


def normalize_columns(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of a DataFrame with snake_case column names."""
    logger.info("Starting normalize_columns")
    try:
        normalized_dataframe = dataframe.copy()
        normalized_dataframe.columns = [to_snake_case(str(name)) for name in dataframe.columns]
        logger.info("Finished normalize_columns")
        return normalized_dataframe
    except Exception as e:
        logger.error(f"Error in normalize_columns: {e}")
        raise


def create_empty_frame(columns: list[str]) -> pd.DataFrame:
    """Return an empty DataFrame with the provided column order."""
    logger.info("Starting create_empty_frame")
    try:
        empty_frame = pd.DataFrame(columns=columns)
        logger.info("Finished create_empty_frame")
        return empty_frame
    except Exception as e:
        logger.error(f"Error in create_empty_frame: {e}")
        raise


def pick_first_available(dataframe: pd.DataFrame, column_names: list[str]) -> pd.Series:
    """Return the first available column from a DataFrame or null values."""
    logger.info("Starting pick_first_available")
    try:
        for column_name in column_names:
            if column_name in dataframe.columns:
                logger.info("Finished pick_first_available")
                return dataframe[column_name]
        null_series = pd.Series([pd.NA] * len(dataframe), index=dataframe.index)
        logger.info("Finished pick_first_available")
        return null_series
    except Exception as e:
        logger.error(f"Error in pick_first_available: {e}")
        raise


def coerce_datetime(series: pd.Series) -> pd.Series:
    """Return a datetime-converted pandas Series."""
    logger.info("Starting coerce_datetime")
    try:
        datetime_series = pd.to_datetime(series, errors="coerce", utc=True)
        logger.info("Finished coerce_datetime")
        return datetime_series
    except Exception as e:
        logger.error(f"Error in coerce_datetime: {e}")
        raise


def coerce_numeric(series: pd.Series) -> pd.Series:
    """Return a numeric-converted pandas Series with nulls filled to zero."""
    logger.info("Starting coerce_numeric")
    try:
        numeric_series = pd.to_numeric(series, errors="coerce").fillna(0.0)
        logger.info("Finished coerce_numeric")
        return numeric_series
    except Exception as e:
        logger.error(f"Error in coerce_numeric: {e}")
        raise


def normalize_email(series: pd.Series) -> pd.Series:
    """Return a lowercase, trimmed email Series."""
    logger.info("Starting normalize_email")
    try:
        email_series = series.astype("string").str.strip().str.lower()
        logger.info("Finished normalize_email")
        return email_series
    except Exception as e:
        logger.error(f"Error in normalize_email: {e}")
        raise


def deduplicate_rows(dataframe: pd.DataFrame, subset: list[str]) -> pd.DataFrame:
    """Drop duplicate rows using the provided business key subset."""
    logger.info("Starting deduplicate_rows")
    try:
        valid_subset = [column_name for column_name in subset if column_name in dataframe.columns]
        if not valid_subset:
            logger.info("Finished deduplicate_rows")
            return dataframe
        deduplicated_dataframe = dataframe.drop_duplicates(subset=valid_subset)
        logger.info("Finished deduplicate_rows")
        return deduplicated_dataframe
    except Exception as e:
        logger.error(f"Error in deduplicate_rows: {e}")
        raise


def save_processed_dataset(dataframe: pd.DataFrame, dataset_name: str) -> Path:
    """Persist a processed dataset using a stable filename."""
    logger.info(f"Starting save_processed_dataset for {dataset_name}")
    try:
        output_path = get_processed_data_dir() / f"{dataset_name}.csv"
        dataframe.to_csv(output_path, index=False)
        logger.info(f"Finished save_processed_dataset for {dataset_name}")
        return output_path
    except Exception as e:
        logger.error(f"Error in save_processed_dataset: {e}")
        raise
