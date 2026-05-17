# Product Requirements Document

## Project Title
End-to-End Data Pipeline for Ecommerce and SaaS Analytics

## 1. Overview
This project will build a production-style ETL pipeline in Python that extracts data from two Supabase/PostgreSQL source systems, transforms the data into analytics-ready datasets with pandas, and loads the curated outputs into a local SQLite warehouse.

The two source domains are:
- Ecommerce
- SaaS

The pipeline will support repeatable execution, logging, local raw data persistence, transformed data persistence, warehouse loading, and basic testing so the project can be used as both a portfolio project and a realistic engineering foundation.

## 2. Problem Statement
Business data often lives in separate operational systems, making cross-functional reporting difficult. Ecommerce teams need order and customer metrics, while SaaS teams need subscription and user activity metrics. Without a unified pipeline, it is hard to answer combined business questions such as:

- Which acquisition channels drive both product purchases and SaaS conversions?
- What is total customer value across ecommerce and subscription products?
- How do refunds, churn, and renewals affect revenue trends?

This project solves that by centralizing both datasets into one analytics warehouse.

## 3. Goals
- Build a clean ETL pipeline from two Supabase/PostgreSQL sources.
- Store raw extracts as CSV files in `data/raw/` without overwriting prior raw data.
- Transform source data into standardized analytics tables in `data/processed/`.
- Load curated data into `data/warehouse/analytics.db`.
- Add logging to `logs/pipeline.log`.
- Support scheduled execution for repeatable refreshes.
- Provide tests for core extraction, transformation, and load logic.

## 4. Non-Goals
- Real-time streaming ingestion
- Complex orchestration platforms such as Airflow
- Cloud warehouse deployment in the first version
- BI dashboard development in the first version
- Change data capture or near-real-time replication

## 5. Users
- Data analyst reviewing combined ecommerce and SaaS metrics
- Data engineering learner building a portfolio-ready project
- Product or business stakeholder needing periodic reporting datasets

## 6. Source Systems
### Ecommerce Source
Expected source tables or equivalent views:
- `customers`
- `orders`
- `order_items`
- `products`
- `payments`

Example business questions:
- Total revenue by day, week, and month
- Top products by revenue and quantity
- Customer repeat purchase rate
- Refund and payment status trends

### SaaS Source
Expected source tables or equivalent views:
- `users`
- `subscriptions`
- `plans`
- `invoices`
- `events` or `usage_events`

Example business questions:
- Monthly recurring revenue
- Active subscribers by plan
- Churn and retention trends
- Trial-to-paid conversion

## 7. Functional Requirements
### Extraction
- Connect to both Supabase/PostgreSQL databases using `sqlalchemy` and `psycopg2`.
- Extract agreed source tables into pandas DataFrames.
- Save each extraction to timestamped CSV files under `data/raw/`.
- Log the start, success, row counts, and failure of each extract step.

### Transformation
- Clean nulls, duplicates, data types, and inconsistent column names.
- Standardize date columns and monetary fields.
- Build transformed outputs for both source-specific and cross-domain analytics.
- Save transformed datasets to `data/processed/` as CSV files.

### Loading
- Load curated tables into SQLite at `data/warehouse/analytics.db`.
- Replace or upsert warehouse tables in a controlled way.
- Validate loaded row counts against transformed datasets.

### Orchestration
- Provide a single pipeline entry point in `main.py`.
- Run extraction, transformation, and loading in sequence.
- Print a clear success message at the end of a successful pipeline run.
- Support scheduled execution using `schedule`.

### Testing
- Add unit tests for transformation logic.
- Add smoke tests for database connection helpers.
- Add validation tests for expected output schema and key metrics logic.

## 8. Data Products
The first warehouse version should include these curated tables:

- `dim_customers`
- `dim_products`
- `dim_plans`
- `fact_ecommerce_orders`
- `fact_ecommerce_order_items`
- `fact_saas_subscriptions`
- `fact_saas_invoices`
- `fact_customer_value`
- `fact_revenue_daily`

## 9. Key Metrics
- Ecommerce gross revenue
- Ecommerce net revenue
- Average order value
- Repeat customer rate
- SaaS monthly recurring revenue
- Active subscriptions
- Churn rate
- Trial-to-paid conversion rate
- Combined customer lifetime value

## 10. Data Transformation Rules
- Use snake_case column names across all outputs.
- Parse all timestamps into consistent datetime fields.
- Store monetary fields as numeric values with clear currency handling.
- Create surrogate keys where needed for warehouse dimensions.
- Deduplicate records based on business keys.
- Keep raw extracts unchanged after writing to `data/raw/`.

## 11. Project Structure
The project will use the existing repository structure:

- `config/` for settings and connection helpers
- `extractors/` for ecommerce and SaaS extraction modules
- `transformers/` for cleaning and modeling logic
- `loaders/` for SQLite load logic
- `orchestration/` for pipeline workflow and scheduling
- `tests/` for unit and smoke tests
- `data/raw/` for immutable raw CSV extracts
- `data/processed/` for transformed CSV outputs
- `data/warehouse/analytics.db` for the SQLite warehouse
- `logs/pipeline.log` for pipeline logs

## 12. Technical Requirements
- Language: Python
- Source connectivity: `sqlalchemy`, `psycopg2-binary`
- Transformation: `pandas`
- Environment management: `.env` with source credentials
- Warehouse: SQLite
- Scheduling: `schedule`
- Testing: `pytest`
- Logging: Python `logging`

## 13. Reliability Requirements
- Every database operation must be wrapped in `try/except`.
- Every function must log start and end events.
- Errors must be logged and raised where failure should stop the pipeline.
- The pipeline must never fail silently.
- Raw extracted files must never be deleted or overwritten.

## 14. MVP Scope
Version 1 should deliver:
- Source connectivity to both databases
- Extraction for core ecommerce and SaaS tables
- Timestamped raw CSV snapshots
- Cleaned transformed CSV outputs
- SQLite warehouse with curated dimensions and facts
- Single-command pipeline run
- Basic test coverage
- Local scheduling support

## 15. Milestones
### Milestone 1: Foundation
- Finalize `.env` contract
- Confirm source table names
- Create shared logging and utility helpers

### Milestone 2: Extraction
- Build ecommerce extractor
- Build SaaS extractor
- Save timestamped raw CSV outputs

### Milestone 3: Transformation
- Create cleaning helpers
- Build ecommerce transformations
- Build SaaS transformations
- Build cross-domain customer value model

### Milestone 4: Loading
- Create SQLite schema
- Load dimension tables
- Load fact tables
- Add row count validation

### Milestone 5: Orchestration
- Implement pipeline runner in `main.py`
- Add scheduling workflow
- Add status output and failure handling

### Milestone 6: Testing and Documentation
- Add pytest coverage
- Document run instructions
- Add sample analytics queries

## 16. Success Criteria
- Pipeline runs end to end from a single command.
- Raw and processed datasets are created in the correct folders.
- Warehouse tables are populated successfully.
- Logs capture both normal execution and errors.
- Tests pass for core transformation and connection behaviors.
- The project can answer cross-domain business questions from one local warehouse.

## 17. Risks and Assumptions
### Assumptions
- Both Supabase systems expose PostgreSQL-compatible access.
- Required tables are accessible with the provided credentials.
- Source schemas are stable enough for an MVP pipeline.

### Risks
- Source schema differences may require custom mapping logic.
- Large tables may need batching or incremental extraction later.
- Cross-domain customer matching may be weak without a shared identifier.

## 18. Initial Backlog
1. Create extractor modules for ecommerce and SaaS tables.
2. Add file naming helpers for timestamped raw and processed CSV outputs.
3. Create transformation modules for orders, customers, subscriptions, and invoices.
4. Create SQLite loader utilities with schema creation support.
5. Implement `main.py` pipeline orchestration.
6. Add pytest tests for transformations and config helpers.
7. Write a short setup guide and sample run instructions.

## 19. Open Questions
- What are the exact source table names in each Supabase project?
- Is there a shared customer identifier between ecommerce and SaaS?
- Should warehouse loads replace full tables or support incremental updates?
- Which timezone should be used for business reporting fields?
- Do we need sample seed data for local development and testing?
