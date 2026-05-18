"""Application settings and database connection helpers."""

from pathlib import Path
import logging
import os
import sys
import time

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine, URL, make_url


BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"
WAREHOUSE_PATH = str(BASE_DIR / "data" / "warehouse" / "analytics.db")
LOG_PATH = str(BASE_DIR / "logs" / "pipeline.log")
BATCH_SIZE = 1000
POSTGRES_CONNECT_TIMEOUT = 10
POSTGRES_CONNECT_RETRIES = 3

(BASE_DIR / "logs").mkdir(parents=True, exist_ok=True)
load_dotenv(dotenv_path=ENV_PATH, override=True)
logging.basicConfig(
    filename=LOG_PATH,
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def _print_status(message: str) -> None:
    """Print a status message with a UTF-8 fallback for Windows consoles."""
    logger.info("Starting _print_status")
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        print(message)
        logger.info("Finished _print_status")
    except Exception as e:
        logger.error(f"Error in _print_status: {e}")
        raise


def _get_env_value(*variable_names: str, default: str = "") -> str:
    """Return the first non-empty environment variable value from the provided names."""
    logger.info(f"Starting _get_env_value for {variable_names}")
    try:
        for variable_name in variable_names:
            value = os.getenv(variable_name, "")
            if value:
                logger.info(f"Finished _get_env_value for {variable_names}")
                return value
        logger.info(f"Finished _get_env_value for {variable_names}")
        return default
    except Exception as e:
        logger.error(f"Error in _get_env_value: {e}")
        raise


def _get_database_config(prefix: str) -> dict[str, str]:
    """Return database settings using the supported environment variable aliases."""
    logger.info(f"Starting _get_database_config for {prefix}")
    try:
        config_map = {
            "ECOM": {
                "user": _get_env_value("ECOM_DB_USER", "ECOMMERCE_DB_USER"),
                "password": _get_env_value("ECOM_DB_PASSWORD", "ECOMMERCE_DB_PASSWORD"),
                "host": _get_env_value("ECOM_DB_HOST", "ECOMMERCE_DB_HOST"),
                "port": _get_env_value("ECOM_DB_PORT", "ECOMMERCE_DB_PORT", default="5432"),
                "database": _get_env_value("ECOM_DB_NAME", "ECOMMERCE_DB_NAME"),
                "sslmode": _get_env_value("ECOM_DB_SSLMODE", "ECOMMERCE_DB_SSLMODE"),
            },
            "SAAS": {
                "user": _get_env_value("SAAS_DB_USER", "SUPABASE_DB_USER"),
                "password": _get_env_value("SAAS_DB_PASSWORD", "SUPABASE_DB_PASSWORD"),
                "host": _get_env_value("SAAS_DB_HOST", "SUPABASE_DB_HOST"),
                "port": _get_env_value("SAAS_DB_PORT", "SUPABASE_DB_PORT", default="5432"),
                "database": _get_env_value("SAAS_DB_NAME", "SUPABASE_DB_NAME"),
                "sslmode": _get_env_value("SAAS_DB_SSLMODE", "SUPABASE_DB_SSLMODE"),
            },
        }
        database_config = config_map[prefix]
        logger.info(f"Finished _get_database_config for {prefix}")
        return database_config
    except Exception as e:
        logger.error(f"Error in _get_database_config: {e}")
        raise


def _get_database_url_override(prefix: str) -> str:
    """Return a full database URL override when one is configured."""
    logger.info(f"Starting _get_database_url_override for {prefix}")
    try:
        url_map = {
            "ECOM": _get_env_value("ECOM_DB_URL", "ECOMMERCE_DB_URL"),
            "SAAS": _get_env_value("SAAS_DB_URL", "SUPABASE_DB_URL"),
        }
        database_url = url_map[prefix]
        logger.info(f"Finished _get_database_url_override for {prefix}")
        return database_url
    except Exception as e:
        logger.error(f"Error in _get_database_url_override: {e}")
        raise


def _apply_sslmode_to_url(database_url: str, sslmode: str) -> str:
    """Return a database URL with sslmode added when it is not already present."""
    logger.info("Starting _apply_sslmode_to_url")
    try:
        if not sslmode:
            logger.info("Finished _apply_sslmode_to_url")
            return database_url
        parsed_url = make_url(database_url)
        if parsed_url.query.get("sslmode"):
            logger.info("Finished _apply_sslmode_to_url")
            return database_url
        updated_query = dict(parsed_url.query)
        updated_query["sslmode"] = sslmode
        updated_url = parsed_url.set(query=updated_query)
        logger.info("Finished _apply_sslmode_to_url")
        return updated_url.render_as_string(hide_password=False)
    except Exception as e:
        logger.error(f"Error in _apply_sslmode_to_url: {e}")
        raise


def _mask_database_url(database_url: str) -> str:
    """Return a database URL string with the password hidden."""
    logger.info("Starting _mask_database_url")
    try:
        masked_url = make_url(database_url).render_as_string(hide_password=True)
        logger.info("Finished _mask_database_url")
        return masked_url
    except Exception as e:
        logger.error(f"Error in _mask_database_url: {e}")
        raise


def _get_connect_timeout() -> int:
    """Return the configured PostgreSQL connection timeout in seconds."""
    logger.info("Starting _get_connect_timeout")
    try:
        timeout_value = _get_env_value("POSTGRES_CONNECT_TIMEOUT", default=str(POSTGRES_CONNECT_TIMEOUT))
        connect_timeout = int(timeout_value)
        logger.info("Finished _get_connect_timeout")
        return connect_timeout
    except Exception as e:
        logger.error(f"Error in _get_connect_timeout: {e}")
        raise


def _get_connect_retries() -> int:
    """Return the configured PostgreSQL connection retry attempts."""
    logger.info("Starting _get_connect_retries")
    try:
        retry_value = _get_env_value("POSTGRES_CONNECT_RETRIES", default=str(POSTGRES_CONNECT_RETRIES))
        connect_retries = max(1, int(retry_value))
        logger.info("Finished _get_connect_retries")
        return connect_retries
    except Exception as e:
        logger.error(f"Error in _get_connect_retries: {e}")
        raise


def get_connection_debug_summary(prefix: str) -> str:
    """Return a safe summary of the resolved connection target for debugging."""
    logger.info(f"Starting get_connection_debug_summary for {prefix}")
    try:
        database_url_override = _get_database_url_override(prefix)
        source = "url_override" if database_url_override else "field_config"
        database_url = _build_database_url(prefix)
        masked_url = _mask_database_url(database_url)
        debug_summary = f"{prefix} source={source} url={masked_url}"
        logger.info(f"Finished get_connection_debug_summary for {prefix}")
        return debug_summary
    except Exception as e:
        logger.error(f"Error in get_connection_debug_summary: {e}")
        raise


def _diagnose_connection_error(error: Exception) -> str:
    """Return a human-readable diagnosis for a database connection error."""
    logger.info("Starting _diagnose_connection_error")
    try:
        error_message = str(error)
        normalized_message = error_message.lower()
        if "10013" in error_message or "permission denied" in normalized_message:
            diagnosis = (
                "Windows blocked the outbound PostgreSQL socket "
                "(WinError 10013). The database URL loaded correctly, "
                "but this machine cannot open the network connection."
            )
            logger.info("Finished _diagnose_connection_error")
            return diagnosis
        logger.info("Finished _diagnose_connection_error")
        return error_message
    except Exception as e:
        logger.error(f"Error in _diagnose_connection_error: {e}")
        raise


def _is_placeholder_value(value: str) -> bool:
    """Return True when an environment value looks like a sample placeholder."""
    logger.info("Starting _is_placeholder_value")
    try:
        normalized_value = value.strip().lower()
        is_placeholder = normalized_value == "" or normalized_value.startswith("your_")
        logger.info("Finished _is_placeholder_value")
        return is_placeholder
    except Exception as e:
        logger.error(f"Error in _is_placeholder_value: {e}")
        raise


def _validate_database_config(prefix: str, database_config: dict[str, str]) -> None:
    """Validate that required database settings are populated with real values."""
    logger.info(f"Starting _validate_database_config for {prefix}")
    try:
        required_fields = ("user", "password", "host", "database")
        invalid_fields = [
            field_name for field_name in required_fields
            if _is_placeholder_value(database_config[field_name])
        ]
        if invalid_fields:
            invalid_field_list = ", ".join(invalid_fields)
            raise ValueError(f"{prefix} database config is not set: {invalid_field_list}")
        logger.info(f"Finished _validate_database_config for {prefix}")
    except Exception as e:
        logger.error(f"Error in _validate_database_config: {e}")
        raise


def _build_database_url(prefix: str) -> str:
    """Build a PostgreSQL SQLAlchemy connection string from environment variables."""
    logger.info(f"Starting _build_database_url for {prefix}")
    try:
        database_url_override = _get_database_url_override(prefix)
        if database_url_override:
            database_config = _get_database_config(prefix)
            database_url = _apply_sslmode_to_url(
                database_url_override,
                database_config["sslmode"],
            )
            logger.info(f"Finished _build_database_url for {prefix}")
            return database_url
        database_config = _get_database_config(prefix)
        _validate_database_config(prefix, database_config)
        query: dict[str, str] = {}
        if database_config["sslmode"]:
            query["sslmode"] = database_config["sslmode"]
        database_url = URL.create(
            "postgresql+psycopg2",
            username=database_config["user"],
            password=database_config["password"],
            host=database_config["host"],
            port=int(database_config["port"]),
            database=database_config["database"],
            query=query,
        )
        logger.info(f"Finished _build_database_url for {prefix}")
        return database_url.render_as_string(hide_password=False)
    except Exception as e:
        logger.error(f"Error in _build_database_url: {e}")
        raise


ECOM_DATABASE_URL = _build_database_url("ECOM")
SAAS_DATABASE_URL = _build_database_url("SAAS")


def _create_db_engine(database_url: str, engine_name: str) -> Engine:
    """Create a SQLAlchemy engine for a database URL."""
    logger.info(f"Starting _create_db_engine for {engine_name}")
    try:
        engine = create_engine(
            database_url,
            pool_pre_ping=True,
            connect_args={"connect_timeout": _get_connect_timeout()},
        )
        logger.info(f"Finished _create_db_engine for {engine_name}")
        return engine
    except Exception as e:
        logger.error(f"Error in _create_db_engine: {e}")
        raise


def get_ecom_engine() -> Engine:
    """Return a SQLAlchemy engine for the ecommerce database."""
    logger.info("Starting get_ecom_engine")
    try:
        engine = _create_db_engine(ECOM_DATABASE_URL, "ecom")
        logger.info("Finished get_ecom_engine")
        return engine
    except Exception as e:
        logger.error(f"Error in get_ecom_engine: {e}")
        raise


def get_saas_engine() -> Engine:
    """Return a SQLAlchemy engine for the SaaS database."""
    logger.info("Starting get_saas_engine")
    try:
        engine = _create_db_engine(SAAS_DATABASE_URL, "saas")
        logger.info("Finished get_saas_engine")
        return engine
    except Exception as e:
        logger.error(f"Error in get_saas_engine: {e}")
        raise


def _test_single_connection(engine: Engine, label: str) -> bool:
    """Test a single database connection and print the result."""
    logger.info(f"Starting _test_single_connection for {label}")
    try:
        connect_retries = _get_connect_retries()
        for attempt_number in range(1, connect_retries + 1):
            try:
                with engine.connect() as connection:
                    connection.execute(text("SELECT 1"))
                _print_status(f"\u2713 {label} DB connected")
                logger.info(f"Finished _test_single_connection for {label}")
                return True
            except Exception as e:
                if attempt_number == connect_retries:
                    failure_reason = _diagnose_connection_error(e)
                    _print_status(f"\u2717 {label} DB failed: {failure_reason}")
                    logger.error(f"Error in _test_single_connection: {e}")
                    return False
                logger.warning(
                    f"{label} DB connection attempt {attempt_number} failed; retrying: {e}"
                )
                time.sleep(1)
    except Exception as e:
        logger.error(f"Error in _test_single_connection: {e}")
        raise


def test_connections() -> bool:
    """Test both source database connections and return True when both succeed."""
    logger.info("Starting test_connections")
    try:
        ecom_connected = False
        saas_connected = False
        try:
            ecom_connected = _test_single_connection(get_ecom_engine(), "Ecom")
        except Exception as e:
            failure_reason = _diagnose_connection_error(e)
            _print_status(f"\u2717 Ecom DB failed: {failure_reason}")
            logger.error(f"Error in test_connections: {e}")
        try:
            saas_connected = _test_single_connection(get_saas_engine(), "SaaS")
        except Exception as e:
            failure_reason = _diagnose_connection_error(e)
            _print_status(f"\u2717 SaaS DB failed: {failure_reason}")
            logger.error(f"Error in test_connections: {e}")
        logger.info("Finished test_connections")
        return ecom_connected and saas_connected
    except Exception as e:
        logger.error(f"Error in test_connections: {e}")
        raise
