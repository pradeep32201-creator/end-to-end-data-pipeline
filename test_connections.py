"""Run source database connection checks for the pipeline."""

import logging

from config.settings import (
    _print_status,
    get_connection_debug_summary,
    test_connections,
)


logger = logging.getLogger(__name__)


def main() -> None:
    """Run the configured connection tests and print the summary result."""
    logger.info("Starting main")
    try:
        _print_status(get_connection_debug_summary("ECOM"))
        _print_status(get_connection_debug_summary("SAAS"))
        connection_results = test_connections()
        print(f"Connection test results: {connection_results}")
        if connection_results:
            _print_status("\u2705 All connections OK - ready to build pipeline")
            print("Connection testing completed successfully.")
        else:
            _print_status("\u274c Fix connection issues before proceeding")
            print("Connection testing completed with failures.")
        logger.info("Finished main")
    except Exception as e:
        logger.error(f"Error in main: {e}")
        raise


if __name__ == "__main__":
    main()
