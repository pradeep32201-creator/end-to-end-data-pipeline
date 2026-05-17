"""Transform SaaS source tables into analytics-ready datasets."""

import logging

import pandas as pd

from transformers.transform_utils import (
    coerce_datetime,
    coerce_numeric,
    create_empty_frame,
    deduplicate_rows,
    normalize_columns,
    normalize_email,
    pick_first_available,
)


logger = logging.getLogger(__name__)


def build_plan_dimension(plans: pd.DataFrame) -> pd.DataFrame:
    """Build the SaaS plan dimension."""
    logger.info("Starting build_plan_dimension")
    columns = ["plan_id", "plan_name", "billing_interval", "monthly_price"]
    try:
        if plans.empty:
            logger.info("Finished build_plan_dimension")
            return create_empty_frame(columns)
        cleaned = deduplicate_rows(normalize_columns(plans), ["id", "plan_id", "name", "plan"])
        dimension = pd.DataFrame({
            "plan_id": pick_first_available(cleaned, ["plan_id", "id", "plan"]).astype("string"),
            "plan_name": pick_first_available(cleaned, ["plan_name", "name", "plan"]).astype("string"),
            "billing_interval": pick_first_available(cleaned, ["billing_interval", "interval"]).astype("string"),
            "monthly_price": coerce_numeric(pick_first_available(cleaned, ["monthly_price", "price", "amount", "mrr"])),
        })
        logger.info("Finished build_plan_dimension")
        return dimension[columns]
    except Exception as e:
        logger.error(f"Error in build_plan_dimension: {e}")
        raise


def build_saas_customers(users: pd.DataFrame) -> pd.DataFrame:
    """Build customer dimension rows sourced from the SaaS user table."""
    logger.info("Starting build_saas_customers")
    columns = ["customer_id", "customer_name", "email", "created_at", "customer_source"]
    try:
        if users.empty:
            logger.info("Finished build_saas_customers")
            return create_empty_frame(columns)
        cleaned = deduplicate_rows(normalize_columns(users), ["id", "user_id", "company_id", "email"])
        dimension = pd.DataFrame({
            "customer_id": pick_first_available(cleaned, ["user_id", "company_id", "id"]).astype("string"),
            "customer_name": pick_first_available(cleaned, ["full_name", "name"]),
            "email": normalize_email(pick_first_available(cleaned, ["email"])),
            "created_at": coerce_datetime(pick_first_available(cleaned, ["created_at", "created_on", "signup_date"])),
            "customer_source": "saas",
        })
        logger.info("Finished build_saas_customers")
        return dimension[columns]
    except Exception as e:
        logger.error(f"Error in build_saas_customers: {e}")
        raise


def build_subscription_facts(subscriptions: pd.DataFrame) -> pd.DataFrame:
    """Build SaaS subscription facts."""
    logger.info("Starting build_subscription_facts")
    columns = ["subscription_id", "customer_id", "plan_id", "status", "started_at", "ended_at", "mrr"]
    try:
        if subscriptions.empty:
            logger.info("Finished build_subscription_facts")
            return create_empty_frame(columns)
        cleaned = deduplicate_rows(normalize_columns(subscriptions), ["id", "subscription_id"])
        facts = pd.DataFrame({
            "subscription_id": pick_first_available(cleaned, ["subscription_id", "id"]).astype("string"),
            "customer_id": pick_first_available(cleaned, ["user_id", "customer_id", "company_id"]).astype("string"),
            "plan_id": pick_first_available(cleaned, ["plan_id", "plan"]).astype("string"),
            "status": pick_first_available(cleaned, ["status", "subscription_status"]).astype("string"),
            "started_at": coerce_datetime(pick_first_available(cleaned, ["started_at", "created_at", "current_period_start", "start_date"])),
            "ended_at": coerce_datetime(pick_first_available(cleaned, ["ended_at", "cancelled_at", "current_period_end", "end_date"])),
            "mrr": coerce_numeric(pick_first_available(cleaned, ["mrr", "monthly_amount", "amount"])),
        })
        logger.info("Finished build_subscription_facts")
        return facts[columns]
    except Exception as e:
        logger.error(f"Error in build_subscription_facts: {e}")
        raise


def build_invoice_facts(invoices: pd.DataFrame) -> pd.DataFrame:
    """Build SaaS invoice facts."""
    logger.info("Starting build_invoice_facts")
    columns = ["invoice_id", "customer_id", "subscription_id", "invoice_date", "status", "amount_paid"]
    try:
        if invoices.empty:
            logger.info("Finished build_invoice_facts")
            return create_empty_frame(columns)
        cleaned = deduplicate_rows(normalize_columns(invoices), ["id", "invoice_id"])
        facts = pd.DataFrame({
            "invoice_id": pick_first_available(cleaned, ["invoice_id", "id"]).astype("string"),
            "customer_id": pick_first_available(cleaned, ["user_id", "customer_id", "company_id"]).astype("string"),
            "subscription_id": pick_first_available(cleaned, ["subscription_id"]).astype("string"),
            "invoice_date": coerce_datetime(pick_first_available(cleaned, ["invoice_date", "created_at", "paid_at", "issued_date", "paid_date"])),
            "status": pick_first_available(cleaned, ["status", "invoice_status"]).astype("string"),
            "amount_paid": coerce_numeric(pick_first_available(cleaned, ["amount_paid", "total", "amount_due", "amount"])),
        })
        logger.info("Finished build_invoice_facts")
        return facts[columns]
    except Exception as e:
        logger.error(f"Error in build_invoice_facts: {e}")
        raise


def transform_saas_data(extracted_data: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Transform extracted SaaS source tables into curated datasets."""
    logger.info("Starting transform_saas_data")
    try:
        users = extracted_data.get("users", pd.DataFrame())
        plans = extracted_data.get("plans", extracted_data.get("subscriptions", pd.DataFrame()))
        subscriptions = extracted_data.get("subscriptions", pd.DataFrame())
        invoices = extracted_data.get("invoices", pd.DataFrame())
        transformed_data = {
            "dim_customers_saas": build_saas_customers(users),
            "dim_plans": build_plan_dimension(plans),
            "fact_saas_subscriptions": build_subscription_facts(subscriptions),
            "fact_saas_invoices": build_invoice_facts(invoices),
        }
        logger.info("Finished transform_saas_data")
        return transformed_data
    except Exception as e:
        logger.error(f"Error in transform_saas_data: {e}")
        raise
