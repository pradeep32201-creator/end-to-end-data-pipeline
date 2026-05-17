"""Tests for transformation helpers and curated dataset builders."""

import pandas as pd

from extractors.extract_utils import resolve_table_names
from transformers.customer_value_transformer import (
    build_cross_domain_datasets,
    build_revenue_daily_fact,
)
from transformers.ecommerce_transformer import transform_ecommerce_data
from transformers.saas_transformer import transform_saas_data
from transformers.transform_utils import normalize_columns, to_snake_case


def test_to_snake_case_normalizes_mixed_text() -> None:
    """Convert mixed-case labels into snake_case names."""
    assert to_snake_case("Customer Name") == "customer_name"
    assert to_snake_case("createdAt") == "created_at"


def test_normalize_columns_updates_dataframe_headers() -> None:
    """Normalize DataFrame headers to the expected snake_case format."""
    dataframe = pd.DataFrame(columns=["Customer ID", "OrderTotal"])

    normalized = normalize_columns(dataframe)

    assert list(normalized.columns) == ["customer_id", "order_total"]


def test_transform_ecommerce_data_builds_expected_facts() -> None:
    """Build curated ecommerce outputs from representative source rows."""
    extracted_data = {
        "customers": pd.DataFrame([{"customer_id": "1", "primary_email": "A@Example.com", "first_name": "Alice", "last_name": "Lee"}]),
        "products": pd.DataFrame([{"product_id": "10", "product_name": "Widget"}]),
        "orders": pd.DataFrame([{"order_id": "100", "customer_id": "1", "created_at": "2026-04-30", "total": 50.0, "payment_status": "paid"}]),
        "order_items": pd.DataFrame([{"order_id": "100", "variant_id": "10", "qty": 2, "unit_price": 25.0, "line_total": 50.0}]),
        "payments": pd.DataFrame([{"order_id": "100", "status": "paid"}]),
    }

    transformed = transform_ecommerce_data(extracted_data)

    assert transformed["dim_customers"].loc[0, "email"] == "a@example.com"
    assert transformed["dim_customers"].loc[0, "customer_name"] == "Alice Lee"
    assert transformed["fact_ecommerce_orders"].loc[0, "payment_status"] == "paid"
    assert transformed["fact_ecommerce_order_items"].loc[0, "line_amount"] == 50.0


def test_transform_saas_data_builds_expected_facts() -> None:
    """Build curated SaaS outputs from representative source rows."""
    extracted_data = {
        "users": pd.DataFrame([{"id": "2", "name": "Bob Corp", "signup_date": "2026-04-01"}]),
        "plans": pd.DataFrame([{"plan": "pro", "mrr": 29.0}]),
        "subscriptions": pd.DataFrame([{"id": "sub_1", "company_id": "2", "plan": "pro", "mrr": 29.0, "start_date": "2026-04-01"}]),
        "invoices": pd.DataFrame([{"id": "inv_1", "company_id": "2", "amount": 29.0, "issued_date": "2026-04-30"}]),
    }

    transformed = transform_saas_data(extracted_data)

    assert transformed["dim_plans"].loc[0, "plan_name"] == "pro"
    assert transformed["fact_saas_subscriptions"].loc[0, "mrr"] == 29.0
    assert transformed["fact_saas_invoices"].loc[0, "amount_paid"] == 29.0
    assert transformed["dim_customers_saas"].loc[0, "customer_id"] == "2"


def test_build_cross_domain_datasets_combines_customer_value() -> None:
    """Combine source facts into customer value and daily revenue datasets."""
    ecommerce_data = transform_ecommerce_data(
        {
            "customers": pd.DataFrame([{"customer_id": "1", "primary_email": "a@example.com", "first_name": "Alice"}]),
            "orders": pd.DataFrame([{"order_id": "100", "customer_id": "1", "created_at": "2026-04-30", "total": 50.0}]),
            "order_items": pd.DataFrame(),
            "products": pd.DataFrame(),
            "payments": pd.DataFrame(),
        }
    )
    saas_data = transform_saas_data(
        {
            "users": pd.DataFrame([{"id": "2", "name": "Bob"}]),
            "plans": pd.DataFrame(),
            "subscriptions": pd.DataFrame(),
            "invoices": pd.DataFrame([{"id": "inv_1", "company_id": "2", "amount": 29.0, "issued_date": "2026-04-30"}]),
        }
    )

    combined = build_cross_domain_datasets(ecommerce_data, saas_data)

    assert "fact_customer_value" in combined
    assert combined["fact_customer_value"]["total_customer_value"].sum() == 79.0
    assert combined["fact_revenue_daily"]["total_revenue"].iloc[0] == 79.0


def test_resolve_table_names_matches_schema_qualified_aliases() -> None:
    """Resolve canonical tables from schema-qualified source table names."""
    available_tables = {
        "ecom.customers",
        "ecom.orders",
        "saas.companies",
        "saas.subscriptions",
    }
    table_candidates = {
        "users": ["saas.users", "saas.companies"],
        "subscriptions": ["public.subscriptions", "saas.subscriptions"],
    }

    resolved_tables = resolve_table_names(available_tables, table_candidates)

    assert resolved_tables == {
        "users": "saas.companies",
        "subscriptions": "saas.subscriptions",
    }


def test_build_revenue_daily_fact_handles_empty_inputs() -> None:
    """Return an empty daily revenue table when both sources are empty."""
    daily_revenue = build_revenue_daily_fact(pd.DataFrame(), pd.DataFrame())

    assert list(daily_revenue.columns) == [
        "revenue_date",
        "ecommerce_revenue",
        "saas_revenue",
        "total_revenue",
    ]
    assert daily_revenue.empty
