# Technical Architecture Document

## Project
End-to-End Data Pipeline for Ecommerce and SaaS Analytics

## 1. Purpose
This document translates the product requirements into a technical blueprint for building the pipeline. It defines the system components, data flow, module boundaries, storage layout, execution model, and implementation standards for the project.

## 2. Architecture Summary
The pipeline follows a batch ETL pattern:

1. Extract data from two Supabase/PostgreSQL sources.
2. Persist immutable raw extracts as timestamped CSV files.
3. Transform raw source data into analytics-ready datasets with pandas.
4. Load curated datasets into a local SQLite warehouse.
5. Run the workflow from a single orchestration entry point with logging and test coverage.

## 3. High-Level System Design
### Source Systems
- Ecommerce Supabase PostgreSQL database
- SaaS Supabase PostgreSQL database

### Processing Layer
- Python extraction modules
- Pandas transformation modules
- SQLite loading modules
- Shared config, logging, and file utility helpers

### Storage Layer
- Raw CSV layer in `data/raw/`
- Processed CSV layer in `data/processed/`
- Analytics warehouse in `data/warehouse/analytics.db`
- Logs in `logs/pipeline.log`

### Execution Layer
- Manual run through `main.py`
- Optional recurring execution through `schedule`

## 4. Repository Module Design
### `config/`
Responsibilities:
- Load environment variables
- Build database URLs
- Create source database engines
- Expose shared constants for paths, batch size, and logging

Planned files:
- `settings.py`
- `logging_config.py`
- `paths.py`

### `extractors/`
Responsibilities:
- Query source tables from ecommerce and SaaS databases
- Return pandas DataFrames
- Write timestamped raw snapshots
- Log extraction metadata and failures

Planned files:
- `ecommerce_extractor.py`
- `saas_extractor.py`
- `extract_utils.py`

### `transformers/`
Responsibilities:
- Clean and standardize raw data
- Apply business rules
- Build dimension and fact datasets
- Save processed outputs

Planned files:
- `ecommerce_transformer.py`
- `saas_transformer.py`
- `customer_value_transformer.py`
- `transform_utils.py`

### `loaders/`
Responsibilities:
- Create SQLite engine or connection
- Create target tables
- Load transformed DataFrames into warehouse tables
- Validate row counts and load outcomes

Planned files:
- `sqlite_loader.py`
- `schema_manager.py`
- `load_utils.py`

### `orchestration/`
Responsibilities:
- Coordinate extract, transform, and load stages
- Manage pipeline sequencing and failure behavior
- Trigger scheduled runs

Planned files:
- `pipeline_runner.py`
- `scheduler.py`

### `tests/`
Responsibilities:
- Validate transformations
- Smoke test configuration and connectivity helpers
- Validate warehouse load behavior and schema expectations

Planned files:
- `test_extractors.py`
- `test_transformers.py`
- `test_loaders.py`
- `test_pipeline_runner.py`

## 5. End-to-End Data Flow
### Step 1: Extract
- Open a connection to the ecommerce source.
- Extract required ecommerce tables into pandas DataFrames.
- Save each table to a timestamped raw CSV path.
- Repeat the same process for the SaaS source.

### Step 2: Transform
- Read DataFrames returned from extractors or raw CSV snapshots.
- Standardize schema, types, null handling, and naming.
- Build source-specific transformed tables.
- Build cross-domain analytics tables such as customer value and daily revenue.
- Save transformed tables to `data/processed/`.

### Step 3: Load
- Connect to SQLite warehouse.
- Create warehouse tables if they do not exist.
- Load transformed dimension tables first.
- Load fact tables second.
- Validate expected row counts.

### Step 4: Orchestrate
- Execute steps in sequence from `main.py`.
- Stop the pipeline on unrecoverable failures.
- Print a success message when the run finishes successfully.

## 6. Source-to-Target Mapping
### Ecommerce
Source tables:
- `customers`
- `orders`
- `order_items`
- `products`
- `payments`

Target outputs:
- `dim_customers`
- `dim_products`
- `fact_ecommerce_orders`
- `fact_ecommerce_order_items`

### SaaS
Source tables:
- `users`
- `subscriptions`
- `plans`
- `invoices`
- `events` or `usage_events`

Target outputs:
- `dim_plans`
- `fact_saas_subscriptions`
- `fact_saas_invoices`

### Cross-Domain
Combined outputs:
- `fact_customer_value`
- `fact_revenue_daily`

## 7. Storage Design
### Raw Layer
Location:
- `data/raw/`

Rules:
- Files must be timestamped.
- Files must never be overwritten.
- One file per source table per extraction run.

Example naming pattern:
- `ecommerce_orders_20260430_101500.csv`
- `saas_subscriptions_20260430_101500.csv`

### Processed Layer
Location:
- `data/processed/`

Rules:
- Files represent cleaned or modeled datasets.
- Latest run may overwrite processed outputs if explicitly intended.
- Filenames should remain stable for easy downstream loading.

Example naming pattern:
- `dim_customers.csv`
- `fact_revenue_daily.csv`

### Warehouse Layer
Location:
- `data/warehouse/analytics.db`

Rules:
- SQLite is the analytics serving layer for version 1.
- Loads should be controlled and validated.

## 8. Database Connectivity Design
### Source Connections
- Use SQLAlchemy engines built from environment variables.
- One engine per source database.
- Use PostgreSQL-compatible URLs via `psycopg2`.

Environment variables:
- `ECOM_DB_HOST`
- `ECOM_DB_PORT`
- `ECOM_DB_NAME`
- `ECOM_DB_USER`
- `ECOM_DB_PASSWORD`
- `SAAS_DB_HOST`
- `SAAS_DB_PORT`
- `SAAS_DB_NAME`
- `SAAS_DB_USER`
- `SAAS_DB_PASSWORD`

### Warehouse Connection
- Use SQLite through SQLAlchemy or `sqlite3`.
- Provide a shared helper to connect to `analytics.db`.

## 9. Logging and Observability
Logging requirements:
- Log the start of every function.
- Log the successful end of every function.
- Log all exceptions using the project error format.
- Log extraction row counts, file write paths, table load counts, and pipeline duration.

Planned log events:
- Pipeline started
- Source connection opened
- Table extracted
- Raw file saved
- Transformation completed
- Warehouse table loaded
- Validation passed or failed
- Pipeline completed

## 10. Error Handling Strategy
- Wrap every database operation in `try/except`.
- Log every exception with `logger.error(f"Error in [function_name]: {e}")`.
- Raise exceptions when a failure should stop the pipeline.
- Return controlled status values only for non-fatal health checks.
- Fail fast when required source tables are missing or inaccessible.

## 11. Transformation Standards
- Use snake_case for all columns and file names.
- Enforce explicit dtypes for IDs, dates, and monetary fields.
- Parse dates with pandas datetime conversion.
- Deduplicate by source business keys.
- Handle nulls with documented defaults or filtering rules.
- Keep transformation functions small and composable.

## 12. Warehouse Schema Design
### Dimension Tables
- `dim_customers`
- `dim_products`
- `dim_plans`

Suggested columns:
- Surrogate key
- Source business key
- Descriptive attributes
- Created or updated timestamps where relevant

### Fact Tables
- `fact_ecommerce_orders`
- `fact_ecommerce_order_items`
- `fact_saas_subscriptions`
- `fact_saas_invoices`
- `fact_customer_value`
- `fact_revenue_daily`

Suggested columns:
- Foreign keys to dimensions where applicable
- Event date
- Measures such as revenue, quantity, status, churn, or subscription counts

## 13. Pipeline Execution Design
### Manual Run
Entry point:
- `python main.py`

Run sequence:
1. Validate configuration
2. Test source connectivity
3. Run extraction
4. Run transformation
5. Run loading
6. Print success message

### Scheduled Run
- Use the `schedule` library for periodic local execution.
- Wrap the full pipeline run in a scheduled job function.
- Log each scheduled run start and outcome.

## 14. Testing Strategy
### Unit Tests
- Column normalization helpers
- Date parsing logic
- Revenue and customer value calculations
- Deduplication and null-handling behavior

### Integration-Style Tests
- Config engine creation
- Raw file path generation
- SQLite table loading
- End-to-end pipeline smoke flow with sample DataFrames

### Test Data Strategy
- Use small in-memory pandas DataFrames.
- Avoid requiring live source databases for most tests.
- Mock external database reads where appropriate.

## 15. Security and Configuration
- Keep secrets only in `.env`.
- Do not hardcode credentials in source code.
- Do not commit actual source credentials.
- Use `.env.example` as the onboarding template.

## 16. Performance Considerations
- Start with full-table batch extraction for MVP.
- Use chunking support for large source tables if needed.
- Revisit incremental loads after the first stable version.
- Keep raw extracts on disk for replay and debugging.

## 17. Open Architecture Decisions
- Whether customer identity across ecommerce and SaaS is matched by email or another shared key
- Whether warehouse loads should use full refresh or selective upsert
- Whether processed files should always be overwritten or timestamped by run
- Whether source extraction should run table by table or domain by domain in batches

## 18. Recommended Build Order
1. Finalize source table contract and key columns.
2. Build shared config, path, and logging helpers.
3. Implement raw file naming and persistence utilities.
4. Implement ecommerce and SaaS extractors.
5. Implement transformation helpers and curated models.
6. Implement SQLite schema creation and loaders.
7. Build orchestration in `main.py` and `orchestration/`.
8. Add tests and sample execution documentation.
