# End-to-End Data Pipeline

![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Supabase-336791?logo=postgresql&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-ETL-150458?logo=pandas&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Warehouse-003B57?logo=sqlite&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-9%20passing-green?logo=pytest&logoColor=white)


> Production-grade ETL pipeline that extracts data from two live PostgreSQL sources (Ecommerce + SaaS), transforms and joins them with pandas, and loads analytics-ready datasets into a local SQLite warehouse, with structured logging, automated testing, and scheduling support.

---

## Why This Project?

Most data analyst portfolios show only SQL queries or static notebooks. This project demonstrates real data engineering skills used in production:

- Connecting to live cloud databases with PostgreSQL and Supabase-compatible connections
- Building modular, maintainable ETL pipelines in Python
- Modeling cross-domain analytics across Ecommerce and SaaS data
- Writing automated tests for pipeline behavior
- Implementing logging, diagnostics, and scheduling

---

## Architecture

```text
+-------------------------------------------------------------+
|                        DATA SOURCES                         |
|                                                             |
|   Ecommerce PostgreSQL          SaaS PostgreSQL             |
|   (Supabase)                    (Supabase)                  |
|   - customers                   - users                     |
|   - orders                      - subscriptions             |
|   - order_items                 - plans                     |
|   - products                    - invoices                  |
|   - payments                    - events                    |
+-------------+----------------------------+------------------+
              |                            |
              v                            v
+-------------------------------------------------------------+
|                     EXTRACT LAYER                           |
|   SQLAlchemy + psycopg2 | Timestamped raw CSV snapshots     |
|   data/raw/ecommerce_orders_YYYYMMDD_HHMMSS.csv             |
+-----------------------------+-------------------------------+
                              |
                              v
+-------------------------------------------------------------+
|                    TRANSFORM LAYER                          |
|   pandas | Type coercion | Deduplication | Cross-domain     |
|                                                             |
|   dim_customers        dim_products       dim_plans         |
|   fact_ecommerce_orders fact_order_items  fact_subscriptions|
|   fact_invoices        fact_customer_value fact_revenue_daily|
+-----------------------------+-------------------------------+
                              |
                              v
+-------------------------------------------------------------+
|                      LOAD LAYER                             |
|        SQLite Warehouse | Row-count validation              |
|             data/warehouse/analytics.db                     |
+-----------------------------+-------------------------------+
                              |
                              v
+-------------------------------------------------------------+
|               ORCHESTRATION AND MONITORING                  |
|       Scheduling | Structured Logging | 9 Automated Tests   |
+-------------------------------------------------------------+
```

---

## Key Features

| Feature | Details |
|---|---|
| Dual-source extraction | Connects to two PostgreSQL databases with SQLAlchemy |
| Immutable raw snapshots | Timestamped CSV extracts are replayable and never overwritten |
| Cross-domain analytics | Combines Ecommerce and SaaS data into unified customer value reporting |
| Curated warehouse tables | Produces dimension and fact datasets for analytics use cases |
| Structured logging | Function-level start, finish, and error logs written to `logs/pipeline.log` |
| Automated testing | 9 pytest tests covering config diagnostics and transformation logic |
| Pipeline scheduling | Built-in recurring execution support with `schedule` |
| Windows-aware diagnostics | Includes WinError 10013 troubleshooting for local connection failures |

---

## Warehouse Data Model

```text
DIMENSIONS                          FACTS
----------                          -----
dim_customers                       fact_ecommerce_orders
dim_products                        fact_ecommerce_order_items
dim_plans                           fact_saas_subscriptions
                                    fact_saas_invoices
                                    fact_customer_value
                                    fact_revenue_daily
```

Cross-domain tables such as `fact_customer_value` and `fact_revenue_daily` support questions like:

- What is total customer value across ecommerce purchases and SaaS invoices?
- How does daily revenue compare between product sales and subscriptions?

---

## Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.13 | Core pipeline language |
| SQLAlchemy | Database connection and query orchestration |
| psycopg2-binary | PostgreSQL driver |
| pandas | Transformation and analytics modeling |
| SQLite | Local analytics warehouse |
| python-dotenv | Environment variable loading |
| schedule | Recurring pipeline execution |
| pytest | Automated test suite |
| Supabase | PostgreSQL-backed source systems |

---

## Project Structure

```text
End to End DataPipeline/
|
+-- config/                  # DB engines, env loading, connection checks
+-- extractors/              # Ecommerce and SaaS extraction modules
+-- transformers/            # Cleaning, modeling, cross-domain logic
+-- loaders/                 # SQLite warehouse loader
+-- orchestration/           # Pipeline runner and scheduler
+-- tests/                   # Pytest test suite
+-- data/
|   +-- raw/                 # Immutable timestamped CSV extracts
|   +-- processed/           # Transformed analytics CSVs
|   +-- warehouse/           # analytics.db SQLite warehouse
+-- docs/                    # PRD and technical architecture
+-- logs/                    # pipeline.log
+-- main.py                  # Single-command entry point
+-- requirements.txt
+-- pytest.ini
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- Access to two PostgreSQL databases or Supabase projects

### 1. Clone the repository

```bash
git clone https://github.com/pradeep32201-creator/end-to-end-data-pipeline.git
cd end-to-end-data-pipeline
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

```bash
# Windows
.\.venv\Scripts\Activate.ps1

# Mac/Linux
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure credentials

```bash
cp .env.example .env
```

Edit `.env` with your source database credentials:

```env
# Ecommerce Database
ECOM_DB_URL=
ECOM_DB_HOST=your-project.supabase.co
ECOM_DB_PORT=5432
ECOM_DB_NAME=postgres
ECOM_DB_USER=postgres
ECOM_DB_PASSWORD=your-password
ECOM_DB_SSLMODE=require

# SaaS Database
SAAS_DB_URL=
SAAS_DB_HOST=your-project.supabase.co
SAAS_DB_PORT=5432
SAAS_DB_NAME=postgres
SAAS_DB_USER=postgres
SAAS_DB_PASSWORD=your-password
SAAS_DB_SSLMODE=require
```

### 6. Run the pipeline

```bash
python main.py
```

Expected successful output:

```text
✓ Ecom DB connected
✓ SaaS DB connected
Pipeline run completed successfully.
Pipeline execution completed successfully.
```

---

## Running Tests

```bash
pytest
```

Current suite:

```text
========================= test session starts =========================
collected 9 items

tests/test_settings.py::test_diagnose_connection_error_for_windows_socket_block PASSED
tests/test_settings.py::test_diagnose_connection_error_for_generic_failure PASSED
tests/test_transformers.py::test_to_snake_case_normalizes_mixed_text PASSED
tests/test_transformers.py::test_normalize_columns_updates_dataframe_headers PASSED
tests/test_transformers.py::test_transform_ecommerce_data_builds_expected_facts PASSED
tests/test_transformers.py::test_transform_saas_data_builds_expected_facts PASSED
tests/test_transformers.py::test_build_cross_domain_datasets_combines_customer_value PASSED
tests/test_transformers.py::test_resolve_table_names_matches_schema_qualified_aliases PASSED
tests/test_transformers.py::test_build_revenue_daily_fact_handles_empty_inputs PASSED

========================== 9 passed in 2.06s ==========================
```

---

## Scheduling

```python
from orchestration.scheduler import start_scheduler

start_scheduler(interval_minutes=60)
```

---

## Sample Pipeline Output

After a successful run, processed datasets are written to `data/processed/`:

```text
dim_customers.csv             -> 10200 rows
dim_products.csv              -> 4000 rows
dim_plans.csv                 -> 500 rows
fact_ecommerce_orders.csv     -> 40000 rows
fact_ecommerce_order_items.csv -> 81806 rows
fact_saas_subscriptions.csv   -> 500 rows
fact_saas_invoices.csv        -> 1500 rows
fact_customer_value.csv       -> 10200 rows
fact_revenue_daily.csv        -> 276 rows
```

The SQLite warehouse is stored at `data/warehouse/analytics.db`.

---

## Architecture Decisions

**Why SQLite for the warehouse?**  
SQLite is portable, zero-setup, and sufficient for local batch ETL at this scale. It can be swapped later for PostgreSQL or a cloud warehouse by updating the SQLAlchemy connection target.

**Why pandas for transformation?**  
pandas is expressive, analyst-friendly, and well suited for batch modeling, joins, type normalization, and aggregation logic.

**Why `schedule` instead of Airflow?**  
The current project stays lightweight and focused on ETL implementation. Airflow would be a natural next step once orchestration infrastructure becomes necessary.

**Why SQLAlchemy?**  
It provides a clean abstraction over database engines and keeps the extraction layer portable across relational systems.

---

## Future Improvements

- Replace SQLite with PostgreSQL or BigQuery
- Add Airflow or Prefect for production orchestration
- Introduce data quality checks
- Add incremental extraction with watermark tracking
- Containerize the pipeline for deployment
- Add a BI or Streamlit dashboard on top of the warehouse

---

## Documentation

- [PRD](docs/prd.md)
- [Technical Architecture](docs/technical_architecture.md)

---

## Author

**Pradeep**  
GitHub: [pradeep32201-creator](https://github.com/pradeep32201-creator)  
LinkedIn: [pradeep-jamalpuriya-2350953a8](https://www.linkedin.com/in/pradeep-jamalpuriya-2350953a8/)

---


