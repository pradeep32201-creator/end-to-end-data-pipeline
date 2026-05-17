"""Shared extraction helpers for source database snapshots."""

from pathlib import Path
import logging

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

from config.settings import BASE_DIR


logger = logging.getLogger(__name__)


def get_run_timestamp() -> str:
    """Return a filesystem-safe UTC timestamp for the current pipeline run."""
    logger.info("Starting get_run_timestamp")
    try:
        timestamp = pd.Timestamp.utcnow().strftime("%Y%m%d_%H%M%S")
        logger.info("Finished get_run_timestamp")
        return timestamp
    except Exception as e:
        logger.error(f"Error in get_run_timestamp: {e}")
        raise


def get_raw_data_dir() -> Path:
    """Return the raw data directory and ensure that it exists."""
    logger.info("Starting get_raw_data_dir")
    try:
        raw_data_dir = BASE_DIR / "data" / "raw"
        raw_data_dir.mkdir(parents=True, exist_ok=True)
        logger.info("Finished get_raw_data_dir")
        return raw_data_dir
    except Exception as e:
        logger.error(f"Error in get_raw_data_dir: {e}")
        raise


def fetch_available_tables(engine: Engine) -> set[str]:
    """Return the set of available non-system schema tables in schema.table format."""
    logger.info("Starting fetch_available_tables")
    query = text(
        """
        SELECT table_schema, table_name
        FROM information_schema.tables
        WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
          AND table_type = 'BASE TABLE'
        """
    )
    try:
        with engine.connect() as connection:
            tables = pd.read_sql_query(query, connection)
        table_names = {
            f"{row.table_schema}.{row.table_name}"
            for row in tables.itertuples(index=False)
        }
        logger.info("Finished fetch_available_tables")
        return table_names
    except Exception as e:
        logger.error(f"Error in fetch_available_tables: {e}")
        raise


def resolve_table_names(
    available_tables: set[str],
    table_candidates: dict[str, list[str]],
) -> dict[str, str]:
    """Return canonical table names mapped to the first matching source table."""
    logger.info("Starting resolve_table_names")
    try:
        available_lookup = {table_name.lower(): table_name for table_name in available_tables}
        resolved_tables = {}
        for canonical_name, candidate_names in table_candidates.items():
            matched_name = find_matching_table(available_lookup, candidate_names)
            if matched_name:
                resolved_tables[canonical_name] = matched_name
        logger.info("Finished resolve_table_names")
        return resolved_tables
    except Exception as e:
        logger.error(f"Error in resolve_table_names: {e}")
        raise


def find_matching_table(
    available_lookup: dict[str, str],
    candidate_names: list[str],
) -> str | None:
    """Return the first available source table matching a configured candidate name."""
    logger.info("Starting find_matching_table")
    try:
        for candidate_name in candidate_names:
            normalized_name = candidate_name.lower()
            if normalized_name in available_lookup:
                logger.info("Finished find_matching_table")
                return available_lookup[normalized_name]
        logger.info("Finished find_matching_table")
        return None
    except Exception as e:
        logger.error(f"Error in find_matching_table: {e}")
        raise


def read_source_table(engine: Engine, table_name: str) -> pd.DataFrame:
    """Read a full source table into a pandas DataFrame."""
    logger.info(f"Starting read_source_table for {table_name}")
    try:
        schema_name, source_table_name = table_name.split(".", maxsplit=1)
        query = text(f"SELECT * FROM {schema_name}.{source_table_name}")
        with engine.connect() as connection:
            dataframe = pd.read_sql_query(query, connection)
        logger.info(f"Finished read_source_table for {table_name}")
        return dataframe
    except Exception as e:
        logger.error(f"Error in read_source_table: {e}")
        raise


def build_raw_snapshot_path(domain: str, table_name: str, run_timestamp: str) -> Path:
    """Return the immutable raw snapshot path for a source table."""
    logger.info(f"Starting build_raw_snapshot_path for {domain}_{table_name}")
    try:
        file_name = f"{domain}_{table_name}_{run_timestamp}.csv"
        snapshot_path = get_raw_data_dir() / file_name
        logger.info(f"Finished build_raw_snapshot_path for {domain}_{table_name}")
        return snapshot_path
    except Exception as e:
        logger.error(f"Error in build_raw_snapshot_path: {e}")
        raise


def save_raw_snapshot(
    dataframe: pd.DataFrame,
    domain: str,
    table_name: str,
    run_timestamp: str,
) -> Path:
    """Write a raw table snapshot without overwriting any previous extract."""
    logger.info(f"Starting save_raw_snapshot for {domain}_{table_name}")
    try:
        snapshot_path = build_raw_snapshot_path(domain, table_name, run_timestamp)
        if snapshot_path.exists():
            raise FileExistsError(f"Raw snapshot already exists: {snapshot_path}")
        dataframe.to_csv(snapshot_path, index=False)
        logger.info(f"Finished save_raw_snapshot for {domain}_{table_name}")
        return snapshot_path
    except Exception as e:
        logger.error(f"Error in save_raw_snapshot: {e}")
        raise


def extract_tables(
    engine: Engine,
    domain: str,
    table_candidates: dict[str, list[str]],
    run_timestamp: str,
) -> dict[str, pd.DataFrame]:
    """Extract available source tables and persist immutable raw snapshots."""
    logger.info(f"Starting extract_tables for {domain}")
    try:
        available_tables = fetch_available_tables(engine)
        resolved_tables = resolve_table_names(available_tables, table_candidates)
        extracted_tables: dict[str, pd.DataFrame] = {}
        logger.info(f"Available {domain} tables: {sorted(available_tables)}")
        logger.info(f"Resolved {domain} tables: {resolved_tables}")
        for canonical_name, source_table_name in resolved_tables.items():
            dataframe = read_source_table(engine, source_table_name)
            save_raw_snapshot(dataframe, domain, canonical_name, run_timestamp)
            extracted_tables[canonical_name] = dataframe
        logger.info(f"Finished extract_tables for {domain}")
        return extracted_tables
    except Exception as e:
        logger.error(f"Error in extract_tables: {e}")
        raise
