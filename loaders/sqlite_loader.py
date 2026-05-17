"""Load transformed datasets into the SQLite analytics warehouse."""

import logging

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from config.settings import WAREHOUSE_PATH


logger = logging.getLogger(__name__)


def get_warehouse_engine() -> Engine:
    """Return a SQLAlchemy engine for the local SQLite warehouse."""
    logger.info("Starting get_warehouse_engine")
    try:
        engine = create_engine(f"sqlite:///{WAREHOUSE_PATH}")
        logger.info("Finished get_warehouse_engine")
        return engine
    except Exception as e:
        logger.error(f"Error in get_warehouse_engine: {e}")
        raise


def load_dataset(engine: Engine, table_name: str, dataframe: pd.DataFrame) -> None:
    """Replace a warehouse table with the provided transformed dataset."""
    logger.info(f"Starting load_dataset for {table_name}")
    try:
        with engine.begin() as connection:
            dataframe.to_sql(table_name, connection, if_exists="replace", index=False)
        logger.info(f"Finished load_dataset for {table_name}")
    except Exception as e:
        logger.error(f"Error in load_dataset: {e}")
        raise


def fetch_loaded_row_count(engine: Engine, table_name: str) -> int:
    """Return the number of rows currently stored in a warehouse table."""
    logger.info(f"Starting fetch_loaded_row_count for {table_name}")
    query = text(f"SELECT COUNT(*) AS row_count FROM {table_name}")
    try:
        with engine.connect() as connection:
            row_count = connection.execute(query).scalar_one()
        logger.info(f"Finished fetch_loaded_row_count for {table_name}")
        return int(row_count)
    except Exception as e:
        logger.error(f"Error in fetch_loaded_row_count: {e}")
        raise


def validate_row_count(engine: Engine, table_name: str, expected_count: int) -> None:
    """Validate that a loaded warehouse table matches the expected row count."""
    logger.info(f"Starting validate_row_count for {table_name}")
    try:
        actual_count = fetch_loaded_row_count(engine, table_name)
        if actual_count != expected_count:
            message = f"{table_name} row count mismatch: expected {expected_count}, got {actual_count}"
            raise ValueError(message)
        logger.info(f"Finished validate_row_count for {table_name}")
    except Exception as e:
        logger.error(f"Error in validate_row_count: {e}")
        raise


def load_datasets(datasets: dict[str, pd.DataFrame]) -> None:
    """Load all transformed datasets into the SQLite warehouse."""
    logger.info("Starting load_datasets")
    try:
        engine = get_warehouse_engine()
        for table_name, dataframe in datasets.items():
            load_dataset(engine, table_name, dataframe)
            validate_row_count(engine, table_name, len(dataframe))
        logger.info("Finished load_datasets")
    except Exception as e:
        logger.error(f"Error in load_datasets: {e}")
        raise
