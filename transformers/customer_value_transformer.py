"""Build cross-domain analytics datasets."""

import logging

import pandas as pd

from transformers.transform_utils import create_empty_frame


logger = logging.getLogger(__name__)


def combine_customer_dimensions(
    ecommerce_customers: pd.DataFrame,
    saas_customers: pd.DataFrame,
) -> pd.DataFrame:
    """Combine ecommerce and SaaS customer dimensions into one dataset."""
    logger.info("Starting combine_customer_dimensions")
    columns = ["customer_id", "customer_name", "email", "created_at", "customer_source"]
    try:
        combined = pd.concat([ecommerce_customers, saas_customers], ignore_index=True)
        if combined.empty:
            logger.info("Finished combine_customer_dimensions")
            return create_empty_frame(columns)
        combined = combined.sort_values(by=["email", "created_at"], na_position="last")
        deduplicated = combined.drop_duplicates(subset=["customer_source", "customer_id"], keep="last")
        logger.info("Finished combine_customer_dimensions")
        return deduplicated[columns]
    except Exception as e:
        logger.error(f"Error in combine_customer_dimensions: {e}")
        raise


def build_customer_value_fact(
    customers: pd.DataFrame,
    ecommerce_orders: pd.DataFrame,
    saas_invoices: pd.DataFrame,
) -> pd.DataFrame:
    """Build a customer value fact table from ecommerce and SaaS revenue."""
    logger.info("Starting build_customer_value_fact")
    columns = ["customer_id", "customer_source", "total_ecommerce_revenue", "total_saas_revenue", "total_customer_value"]
    try:
        if customers.empty:
            logger.info("Finished build_customer_value_fact")
            return create_empty_frame(columns)
        ecommerce_totals = ecommerce_orders.groupby("customer_id", dropna=False)["total_amount"].sum()
        saas_totals = saas_invoices.groupby("customer_id", dropna=False)["amount_paid"].sum()
        facts = customers[["customer_id", "customer_source"]].drop_duplicates().copy()
        facts["total_ecommerce_revenue"] = facts["customer_id"].map(ecommerce_totals).fillna(0.0)
        facts["total_saas_revenue"] = facts["customer_id"].map(saas_totals).fillna(0.0)
        facts["total_customer_value"] = facts["total_ecommerce_revenue"] + facts["total_saas_revenue"]
        logger.info("Finished build_customer_value_fact")
        return facts[columns]
    except Exception as e:
        logger.error(f"Error in build_customer_value_fact: {e}")
        raise


def build_revenue_daily_fact(
    ecommerce_orders: pd.DataFrame,
    saas_invoices: pd.DataFrame,
) -> pd.DataFrame:
    """Build a daily revenue fact table across ecommerce and SaaS domains."""
    logger.info("Starting build_revenue_daily_fact")
    columns = ["revenue_date", "ecommerce_revenue", "saas_revenue", "total_revenue"]
    try:
        ecommerce_daily = summarize_daily_revenue(ecommerce_orders, "order_date", "total_amount")
        saas_daily = summarize_daily_revenue(saas_invoices, "invoice_date", "amount_paid")
        daily_revenue = ecommerce_daily.merge(saas_daily, on="revenue_date", how="outer").fillna(0.0)
        if daily_revenue.empty:
            logger.info("Finished build_revenue_daily_fact")
            return create_empty_frame(columns)
        daily_revenue["total_revenue"] = daily_revenue["ecommerce_revenue"] + daily_revenue["saas_revenue"]
        logger.info("Finished build_revenue_daily_fact")
        return daily_revenue.sort_values("revenue_date")[columns]
    except Exception as e:
        logger.error(f"Error in build_revenue_daily_fact: {e}")
        raise


def summarize_daily_revenue(
    dataframe: pd.DataFrame,
    date_column: str,
    value_column: str,
) -> pd.DataFrame:
    """Summarize daily revenue for a single source fact table."""
    logger.info("Starting summarize_daily_revenue")
    try:
        if dataframe.empty or date_column not in dataframe.columns or value_column not in dataframe.columns:
            column_name = infer_revenue_column(value_column)
            logger.info("Finished summarize_daily_revenue")
            return create_empty_frame(["revenue_date", column_name])
        summary = dataframe[[date_column, value_column]].copy()
        summary["revenue_date"] = pd.to_datetime(summary[date_column], errors="coerce").dt.date
        summary = summary.dropna(subset=["revenue_date"])
        summary = summary.groupby("revenue_date", as_index=False)[value_column].sum()
        renamed = summary.rename(columns={value_column: infer_revenue_column(value_column)})
        logger.info("Finished summarize_daily_revenue")
        return renamed
    except Exception as e:
        logger.error(f"Error in summarize_daily_revenue: {e}")
        raise


def infer_revenue_column(value_column: str) -> str:
    """Infer the standard revenue column name from a measure column."""
    logger.info("Starting infer_revenue_column")
    try:
        column_name = "ecommerce_revenue" if value_column == "total_amount" else "saas_revenue"
        logger.info("Finished infer_revenue_column")
        return column_name
    except Exception as e:
        logger.error(f"Error in infer_revenue_column: {e}")
        raise


def build_cross_domain_datasets(
    ecommerce_data: dict[str, pd.DataFrame],
    saas_data: dict[str, pd.DataFrame],
) -> dict[str, pd.DataFrame]:
    """Build cross-domain datasets from transformed ecommerce and SaaS tables."""
    logger.info("Starting build_cross_domain_datasets")
    try:
        empty_customer_frame = create_empty_frame(
            ["customer_id", "customer_name", "email", "created_at", "customer_source"]
        )
        empty_order_frame = create_empty_frame(
            ["order_id", "customer_id", "order_date", "status", "payment_status", "total_amount"]
        )
        empty_invoice_frame = create_empty_frame(
            ["invoice_id", "customer_id", "subscription_id", "invoice_date", "status", "amount_paid"]
        )
        customers = combine_customer_dimensions(
            ecommerce_data.get("dim_customers", empty_customer_frame),
            saas_data.get("dim_customers_saas", empty_customer_frame),
        )
        cross_domain_data = {
            "dim_customers": customers,
            "fact_customer_value": build_customer_value_fact(
                customers,
                ecommerce_data.get("fact_ecommerce_orders", empty_order_frame),
                saas_data.get("fact_saas_invoices", empty_invoice_frame),
            ),
            "fact_revenue_daily": build_revenue_daily_fact(
                ecommerce_data.get("fact_ecommerce_orders", empty_order_frame),
                saas_data.get("fact_saas_invoices", empty_invoice_frame),
            ),
        }
        logger.info("Finished build_cross_domain_datasets")
        return cross_domain_data
    except Exception as e:
        logger.error(f"Error in build_cross_domain_datasets: {e}")
        raise
