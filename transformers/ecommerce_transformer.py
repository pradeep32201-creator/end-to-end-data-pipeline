"""Transform ecommerce source tables into analytics-ready datasets."""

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


def build_customer_dimension(customers: pd.DataFrame) -> pd.DataFrame:
    """Build the ecommerce-backed customer dimension."""
    logger.info("Starting build_customer_dimension")
    columns = ["customer_id", "customer_name", "email", "created_at", "customer_source"]
    try:
        if customers.empty:
            logger.info("Finished build_customer_dimension")
            return create_empty_frame(columns)
        cleaned = deduplicate_rows(normalize_columns(customers), ["id", "customer_id", "email"])
        customer_name = pick_first_available(cleaned, ["customer_name", "full_name", "name"])
        if customer_name.isna().all():
            customer_name = (
                pick_first_available(cleaned, ["first_name"]).fillna("").astype("string").str.strip()
                + " "
                + pick_first_available(cleaned, ["last_name"]).fillna("").astype("string").str.strip()
            ).str.strip()
        dimension = pd.DataFrame({
            "customer_id": pick_first_available(cleaned, ["customer_id", "id"]).astype("string"),
            "customer_name": customer_name.replace("", pd.NA),
            "email": normalize_email(pick_first_available(cleaned, ["email", "primary_email"])),
            "created_at": coerce_datetime(pick_first_available(cleaned, ["created_at", "created_on"])),
            "customer_source": "ecommerce",
        })
        logger.info("Finished build_customer_dimension")
        return dimension[columns]
    except Exception as e:
        logger.error(f"Error in build_customer_dimension: {e}")
        raise


def build_product_dimension(products: pd.DataFrame) -> pd.DataFrame:
    """Build the ecommerce product dimension."""
    logger.info("Starting build_product_dimension")
    columns = ["product_id", "product_name", "category", "unit_price"]
    try:
        if products.empty:
            logger.info("Finished build_product_dimension")
            return create_empty_frame(columns)
        cleaned = deduplicate_rows(normalize_columns(products), ["id", "product_id", "sku"])
        dimension = pd.DataFrame({
            "product_id": pick_first_available(cleaned, ["product_id", "id", "sku"]).astype("string"),
            "product_name": pick_first_available(cleaned, ["product_name", "name", "title"]),
            "category": pick_first_available(cleaned, ["category", "category_name", "category_id"]),
            "unit_price": coerce_numeric(pick_first_available(cleaned, ["price", "unit_price", "list_price"])),
        })
        logger.info("Finished build_product_dimension")
        return dimension[columns]
    except Exception as e:
        logger.error(f"Error in build_product_dimension: {e}")
        raise


def build_order_facts(orders: pd.DataFrame, payments: pd.DataFrame) -> pd.DataFrame:
    """Build ecommerce order facts with payment enrichment when available."""
    logger.info("Starting build_order_facts")
    columns = ["order_id", "customer_id", "order_date", "status", "payment_status", "total_amount"]
    try:
        if orders.empty:
            logger.info("Finished build_order_facts")
            return create_empty_frame(columns)
        cleaned = deduplicate_rows(normalize_columns(orders), ["id", "order_id"])
        facts = pd.DataFrame({
            "order_id": pick_first_available(cleaned, ["order_id", "id"]).astype("string"),
            "customer_id": pick_first_available(cleaned, ["customer_id", "user_id"]).astype("string"),
            "order_date": coerce_datetime(pick_first_available(cleaned, ["order_date", "created_at", "ordered_at"])),
            "status": pick_first_available(cleaned, ["status", "order_status"]).astype("string"),
            "payment_status": pick_first_available(cleaned, ["payment_status", "status"]).fillna("unknown").astype("string"),
            "total_amount": coerce_numeric(pick_first_available(cleaned, ["total_amount", "amount", "grand_total", "total", "subtotal"])),
        })
        enriched_facts = merge_payment_status(facts, payments)
        logger.info("Finished build_order_facts")
        return enriched_facts[columns]
    except Exception as e:
        logger.error(f"Error in build_order_facts: {e}")
        raise


def merge_payment_status(order_facts: pd.DataFrame, payments: pd.DataFrame) -> pd.DataFrame:
    """Merge aggregated payment status into ecommerce order facts."""
    logger.info("Starting merge_payment_status")
    try:
        if payments.empty:
            logger.info("Finished merge_payment_status")
            return order_facts
        cleaned = normalize_columns(payments)
        payment_frame = pd.DataFrame({
            "order_id": pick_first_available(cleaned, ["order_id"]).astype("string"),
            "payment_status": pick_first_available(cleaned, ["status", "payment_status"]).astype("string"),
        }).dropna(subset=["order_id"])
        payment_frame = payment_frame.drop_duplicates(subset=["order_id"], keep="last")
        merged_frame = order_facts.drop(columns=["payment_status"]).merge(payment_frame, on="order_id", how="left")
        merged_frame["payment_status"] = merged_frame["payment_status"].fillna("unknown")
        logger.info("Finished merge_payment_status")
        return merged_frame
    except Exception as e:
        logger.error(f"Error in merge_payment_status: {e}")
        raise


def build_order_item_facts(order_items: pd.DataFrame) -> pd.DataFrame:
    """Build ecommerce order item facts."""
    logger.info("Starting build_order_item_facts")
    columns = ["order_item_id", "order_id", "product_id", "quantity", "line_amount"]
    try:
        if order_items.empty:
            logger.info("Finished build_order_item_facts")
            return create_empty_frame(columns)
        cleaned = deduplicate_rows(normalize_columns(order_items), ["id", "order_item_id"])
        unit_price = coerce_numeric(pick_first_available(cleaned, ["unit_price", "price"]))
        quantity = coerce_numeric(pick_first_available(cleaned, ["quantity", "qty"]))
        line_amount = coerce_numeric(pick_first_available(cleaned, ["line_amount", "subtotal", "total_price", "line_total"]))
        facts = pd.DataFrame({
            "order_item_id": pick_first_available(cleaned, ["order_item_id", "id"]).astype("string"),
            "order_id": pick_first_available(cleaned, ["order_id"]).astype("string"),
            "product_id": pick_first_available(cleaned, ["product_id", "variant_id", "sku"]).astype("string"),
            "quantity": quantity,
            "line_amount": line_amount.where(line_amount.ne(0), quantity * unit_price),
        })
        logger.info("Finished build_order_item_facts")
        return facts[columns]
    except Exception as e:
        logger.error(f"Error in build_order_item_facts: {e}")
        raise


def transform_ecommerce_data(extracted_data: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Transform extracted ecommerce source tables into curated datasets."""
    logger.info("Starting transform_ecommerce_data")
    try:
        customers = extracted_data.get("customers", pd.DataFrame())
        products = extracted_data.get("products", pd.DataFrame())
        orders = extracted_data.get("orders", pd.DataFrame())
        order_items = extracted_data.get("order_items", pd.DataFrame())
        payments = extracted_data.get("payments", pd.DataFrame())
        transformed_data = {
            "dim_customers": build_customer_dimension(customers),
            "dim_products": build_product_dimension(products),
            "fact_ecommerce_orders": build_order_facts(orders, payments),
            "fact_ecommerce_order_items": build_order_item_facts(order_items),
        }
        logger.info("Finished transform_ecommerce_data")
        return transformed_data
    except Exception as e:
        logger.error(f"Error in transform_ecommerce_data: {e}")
        raise
