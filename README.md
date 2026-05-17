# End-to-End Data Pipeline

A production-style Python ETL pipeline that extracts operational data from two PostgreSQL sources, transforms it with `pandas`, and loads analytics-ready datasets into a local SQLite warehouse.

This project is structured for maintainability and observability, with clear module boundaries for extraction, transformation, loading, orchestration, configuration, logging, and tests.

## Overview

The pipeline integrates two domains:

- Ecommerce data from PostgreSQL
- SaaS data from PostgreSQL or Supabase-backed PostgreSQL

It follows a batch ETL flow:

1. Validate source database connectivity
2. Extract source tables into pandas DataFrames
3. Persist immutable raw CSV snapshots to `data/raw/`
4. Transform source data into curated analytics datasets
5. Save processed CSV outputs to `data/processed/`
6. Load curated datasets into `data/warehouse/analytics.db`

## Features

- Dual-source PostgreSQL extraction with SQLAlchemy and `psycopg2`
- Immutable raw snapshot storage for replay and auditability
- Reusable transformation helpers built with `pandas`
- Cross-domain analytics outputs such as customer value and daily revenue
- SQLite warehouse loading with row-count validation
- Structured logging to `logs/pipeline.log`
- Local scheduling support with the `schedule` library
- Automated tests for configuration and transformation behavior

## Repository Structure

```text
.
|-- config/                # Environment loading, paths, engines, connection checks
|-- data/
|   |-- raw/               # Immutable extracted CSV snapshots
|   |-- processed/         # Curated transformed CSV outputs
|   `-- warehouse/         # SQLite analytics warehouse
|-- docs/                  # PRD and technical architecture
|-- extractors/            # Source-specific extraction workflows and helpers
|-- loaders/               # SQLite loading utilities
|-- logs/                  # Pipeline logs
|-- orchestration/         # End-to-end runner and scheduler
|-- tests/                 # Pytest suite
|-- transformers/          # Data cleaning and analytics model builders
|-- main.py                # Command-line entry point
`-- requirements.txt       # Project dependencies
```

## Data Flow

### Extract

The pipeline reads from source tables in the ecommerce and SaaS domains and writes timestamped raw snapshots such as:

- `data/raw/ecommerce_orders_YYYYMMDD_HHMMSS.csv`
- `data/raw/saas_subscriptions_YYYYMMDD_HHMMSS.csv`

Raw files are intentionally immutable and are not overwritten.

### Transform

The transformation layer standardizes column names, coerces types, deduplicates records, and produces analytics-ready datasets, including:

- `dim_customers`
- `dim_products`
- `dim_plans`
- `fact_ecommerce_orders`
- `fact_ecommerce_order_items`
- `fact_saas_subscriptions`
- `fact_saas_invoices`
- `fact_customer_value`
- `fact_revenue_daily`

Processed datasets are also exported as stable CSV files under `data/processed/`.

### Load

Curated datasets are loaded into the local SQLite warehouse:

- `data/warehouse/analytics.db`

Each table load is validated against the expected DataFrame row count.

## Tech Stack

- Python
- SQLAlchemy
- `psycopg2-binary`
- pandas
- SQLite
- python-dotenv
- schedule
- pytest

## Getting Started

### 1. Clone the repository

```powershell
git clone <your-repository-url>
cd "End to End DataPipeline"
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and provide valid database credentials.

Required source configuration supports either field-based credentials or a full URL override.

#### Ecommerce source

```env
ECOM_DB_URL=
ECOM_DB_HOST=your_ecommerce_host
ECOM_DB_PORT=5432
ECOM_DB_NAME=your_ecommerce_database
ECOM_DB_USER=your_ecommerce_user
ECOM_DB_PASSWORD=your_ecommerce_password
ECOM_DB_SSLMODE=require
```

#### SaaS source

```env
SAAS_DB_URL=
SAAS_DB_HOST=your_saas_host
SAAS_DB_PORT=5432
SAAS_DB_NAME=your_saas_database
SAAS_DB_USER=your_saas_user
SAAS_DB_PASSWORD=your_saas_password
SAAS_DB_SSLMODE=require
```

#### Optional pipeline settings

```env
WAREHOUSE_PATH=data/warehouse/analytics.db
LOG_PATH=logs/pipeline.log
BATCH_SIZE=1000
```

## Running the Pipeline

Run the full ETL workflow from the project root:

```powershell
python main.py
```

On success, the script prints:

```text
Pipeline execution completed successfully.
```

## Running Tests

```powershell
pytest
```

Current tests focus on:

- Connection diagnostics
- Configuration helpers
- Transformation logic
- Cross-domain analytics outputs

## Scheduling

The project includes a scheduler in [`orchestration/scheduler.py`](/C:/Users/hp/Desktop/Codex/End%20to%20End%20DataPipeline/orchestration/scheduler.py) for recurring local execution.

Example usage from Python:

```python
from orchestration.scheduler import start_scheduler

start_scheduler(interval_minutes=60)
```

## Logging and Observability

Pipeline logs are written to:

- `logs/pipeline.log`

The codebase logs:

- Function start and end events
- Connection status
- Extraction and load activity
- Raised exceptions using a consistent error format

## Source Table Coverage

### Ecommerce candidates

- `customers`
- `orders`
- `order_items`
- `products`
- `payments`

### SaaS candidates

- `users`
- `subscriptions`
- `plans`
- `invoices`
- `events`
- `usage_events`

The extractor resolves the first available source table from configured schema-qualified candidates, which helps the pipeline adapt to small schema differences across environments.

## Output Locations

- Raw extracts: `data/raw/`
- Processed datasets: `data/processed/`
- Warehouse database: `data/warehouse/analytics.db`
- Logs: `logs/pipeline.log`

## Troubleshooting

### Connection validation fails

The pipeline performs source connection checks before extraction. If a connection fails, review:

- `.env` values
- Host, port, user, password, and database name
- SSL requirements
- Local firewall or Windows socket restrictions

The settings module includes specific diagnostics for Windows `WinError 10013` socket permission failures.

### Raw files already exist

Raw snapshot names are timestamped and protected against overwrite. If a duplicate filename is encountered, verify the run timestamp logic or stale retry behavior before rerunning.

### Missing source tables

The extractor uses schema-qualified table candidates. If a canonical table is not found, confirm the table exists in the source database and matches one of the configured candidate names.

## Documentation

Additional project documentation is available in:

- [`docs/prd.md`](/C:/Users/hp/Desktop/Codex/End%20to%20End%20DataPipeline/docs/prd.md)
- [`docs/technical_architecture.md`](/C:/Users/hp/Desktop/Codex/End%20to%20End%20DataPipeline/docs/technical_architecture.md)

## Development Notes

- Secrets should remain in `.env` and never be committed
- Raw extracted data should never be deleted or overwritten
- New pipeline functions should follow the repository logging, typing, and docstring conventions
- Database operations should remain wrapped in `try/except` blocks with explicit error logging

## License

Add your preferred license information here if this project will be distributed externally.
