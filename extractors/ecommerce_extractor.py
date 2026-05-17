"""Extraction workflow for ecommerce source tables."""

import logging

import pandas as pd

from config.settings import get_ecom_engine
from extractors.extract_utils import extract_tables


logger = logging.getLogger(__name__)

ECOMMERCE_TABLES = {
    "customers": ["ecom.customers", "public.customers"],
    "orders": ["ecom.orders", "public.orders"],
    "order_items": ["ecom.order_items", "public.order_items"],
    "products": ["ecom.products", "public.products"],
    "payments": [
        "ecom.payment_intents",
        "ecom.payment_transactions",
        "public.payments",
    ],
}


def extract_ecommerce_data(run_timestamp: str) -> dict[str, pd.DataFrame]:
    """Extract the configured ecommerce source tables into DataFrames."""
    logger.info("Starting extract_ecommerce_data")
    try:
        ecommerce_data = extract_tables(
            get_ecom_engine(),
            "ecommerce",
            ECOMMERCE_TABLES,
            run_timestamp,
        )
        logger.info("Finished extract_ecommerce_data")
        return ecommerce_data
    except Exception as e:
        logger.error(f"Error in extract_ecommerce_data: {e}")
        raise
