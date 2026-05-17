"""Pipeline runner that coordinates extract, transform, and load stages."""

import logging

import pandas as pd

from config.settings import _print_status, test_connections
from extractors.ecommerce_extractor import extract_ecommerce_data
from extractors.extract_utils import get_run_timestamp
from extractors.saas_extractor import extract_saas_data
from loaders.sqlite_loader import load_datasets
from transformers.customer_value_transformer import build_cross_domain_datasets
from transformers.ecommerce_transformer import transform_ecommerce_data
from transformers.saas_transformer import transform_saas_data
from transformers.transform_utils import save_processed_dataset


logger = logging.getLogger(__name__)


def persist_processed_datasets(datasets: dict[str, pd.DataFrame]) -> None:
    """Persist processed datasets to stable CSV files."""
    logger.info("Starting persist_processed_datasets")
    try:
        for dataset_name, dataframe in datasets.items():
            save_processed_dataset(dataframe, dataset_name)
        logger.info("Finished persist_processed_datasets")
    except Exception as e:
        logger.error(f"Error in persist_processed_datasets: {e}")
        raise


def merge_transformed_datasets(
    ecommerce_data: dict[str, pd.DataFrame],
    saas_data: dict[str, pd.DataFrame],
) -> dict[str, pd.DataFrame]:
    """Merge source-specific and cross-domain transformed datasets."""
    logger.info("Starting merge_transformed_datasets")
    try:
        cross_domain_data = build_cross_domain_datasets(ecommerce_data, saas_data)
        merged_data = {**ecommerce_data, **saas_data, **cross_domain_data}
        merged_data.pop("dim_customers_saas", None)
        logger.info("Finished merge_transformed_datasets")
        return merged_data
    except Exception as e:
        logger.error(f"Error in merge_transformed_datasets: {e}")
        raise


def run_pipeline() -> None:
    """Run the full ETL pipeline from extraction through warehouse loading."""
    logger.info("Starting run_pipeline")
    try:
        if not test_connections():
            raise ConnectionError("Source database connectivity validation failed.")
        run_timestamp = get_run_timestamp()
        ecommerce_raw = extract_ecommerce_data(run_timestamp)
        saas_raw = extract_saas_data(run_timestamp)
        ecommerce_data = transform_ecommerce_data(ecommerce_raw)
        saas_data = transform_saas_data(saas_raw)
        transformed_data = merge_transformed_datasets(ecommerce_data, saas_data)
        persist_processed_datasets(transformed_data)
        load_datasets(transformed_data)
        _print_status("Pipeline run completed successfully.")
        logger.info("Finished run_pipeline")
    except Exception as e:
        logger.error(f"Error in run_pipeline: {e}")
        raise
