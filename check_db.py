"""Inspect the SQLite warehouse and print row counts for each table."""

from pathlib import Path
import logging
import sqlite3


logger = logging.getLogger(__name__)
WAREHOUSE_PATH = Path(__file__).resolve().parent / "data" / "warehouse" / "analytics.db"


def validate_warehouse_path() -> Path:
    """Return the warehouse path when the SQLite database file exists."""
    logger.info("Starting validate_warehouse_path")
    try:
        if not WAREHOUSE_PATH.exists():
            raise FileNotFoundError(f"Warehouse database not found: {WAREHOUSE_PATH}")
        logger.info("Finished validate_warehouse_path")
        return WAREHOUSE_PATH
    except Exception as e:
        logger.error(f"Error in validate_warehouse_path: {e}")
        raise


def get_table_names(connection: sqlite3.Connection) -> list[str]:
    """Return the list of user tables stored in the SQLite warehouse."""
    logger.info("Starting get_table_names")
    query = """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """
    try:
        cursor = connection.execute(query)
        table_names = [str(row[0]) for row in cursor.fetchall()]
        logger.info("Finished get_table_names")
        return table_names
    except Exception as e:
        logger.error(f"Error in get_table_names: {e}")
        raise


def get_row_count(connection: sqlite3.Connection, table_name: str) -> int:
    """Return the number of rows stored in the provided warehouse table."""
    logger.info(f"Starting get_row_count for {table_name}")
    query = f"SELECT COUNT(*) FROM {table_name}"
    try:
        row_count = connection.execute(query).fetchone()[0]
        logger.info(f"Finished get_row_count for {table_name}")
        return int(row_count)
    except Exception as e:
        logger.error(f"Error in get_row_count: {e}")
        raise


def main() -> None:
    """Connect to the SQLite warehouse and print row counts for each table."""
    logger.info("Starting main")
    try:
        warehouse_path = validate_warehouse_path()
        with sqlite3.connect(warehouse_path) as connection:
            table_names = get_table_names(connection)
            for table_name in table_names:
                row_count = get_row_count(connection, table_name)
                print(f"{table_name}: {row_count} rows")
        print("Database check completed successfully.")
        logger.info("Finished main")
    except Exception as e:
        logger.error(f"Error in main: {e}")
        raise


if __name__ == "__main__":
    main()
