"""Local scheduling support for the batch pipeline."""

import logging
import time

import schedule

from orchestration.pipeline_runner import run_pipeline


logger = logging.getLogger(__name__)


def run_scheduled_pipeline() -> None:
    """Run the pipeline for a scheduled job invocation."""
    logger.info("Starting run_scheduled_pipeline")
    try:
        run_pipeline()
        logger.info("Finished run_scheduled_pipeline")
    except Exception as e:
        logger.error(f"Error in run_scheduled_pipeline: {e}")
        raise


def start_scheduler(interval_minutes: int) -> None:
    """Start a simple recurring scheduler for the ETL pipeline."""
    logger.info("Starting start_scheduler")
    try:
        schedule.every(interval_minutes).minutes.do(run_scheduled_pipeline)
        while True:
            schedule.run_pending()
            time.sleep(1)
        logger.info("Finished start_scheduler")
    except Exception as e:
        logger.error(f"Error in start_scheduler: {e}")
        raise
