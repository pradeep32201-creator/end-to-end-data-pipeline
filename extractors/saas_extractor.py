"""Extraction workflow for SaaS source tables."""

import logging

import pandas as pd

from config.settings import get_saas_engine
from extractors.extract_utils import extract_tables


logger = logging.getLogger(__name__)

SAAS_TABLES = {
    "users": ["saas.companies", "saas.users", "public.users"],
    "subscriptions": ["saas.subscriptions", "public.subscriptions"],
    "plans": ["saas.plans", "saas.subscriptions", "public.plans"],
    "invoices": ["saas.invoices", "public.invoices"],
    "events": ["saas.events", "public.events"],
    "usage_events": ["saas.usage_events", "saas.events", "public.usage_events"],
}


def extract_saas_data(run_timestamp: str) -> dict[str, pd.DataFrame]:
    """Extract the configured SaaS source tables into DataFrames."""
    logger.info("Starting extract_saas_data")
    try:
        saas_data = extract_tables(
            get_saas_engine(),
            "saas",
            SAAS_TABLES,
            run_timestamp,
        )
        logger.info("Finished extract_saas_data")
        return saas_data
    except Exception as e:
        logger.error(f"Error in extract_saas_data: {e}")
        raise
