"""Project entry point for the end-to-end ETL pipeline."""

import logging

from orchestration.pipeline_runner import run_pipeline


logger = logging.getLogger(__name__)


def main() -> None:
    """Run the production ETL pipeline from the command line."""
    logger.info("Starting main")
    try:
        run_pipeline()
        print("Pipeline execution completed successfully.")
        logger.info("Finished main")
    except Exception as e:
        logger.error(f"Error in main: {e}")
        raise


if __name__ == "__main__":
    main()
