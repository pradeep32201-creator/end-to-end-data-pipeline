"""Tests for connection-setting helpers."""

from pytest import MonkeyPatch

from config import settings


class _FakeConnection:
    """Simple context manager that simulates a successful DB connection."""

    def __enter__(self) -> "_FakeConnection":
        """Return the fake connection instance."""
        return self

    def __exit__(self, exc_type: object, exc: object, traceback: object) -> None:
        """Exit the fake connection context without suppressing exceptions."""

    def execute(self, query: object) -> None:
        """Pretend to execute a simple connectivity query."""


class _RetryEngine:
    """Engine stub that fails a fixed number of times before succeeding."""

    def __init__(self, failures_before_success: int) -> None:
        """Store the number of failed connection attempts to simulate."""
        self.failures_before_success = failures_before_success
        self.attempts = 0

    def connect(self) -> _FakeConnection:
        """Raise until the configured failure budget is exhausted."""
        self.attempts += 1
        if self.attempts <= self.failures_before_success:
            raise OSError("[WinError 10013] Permission denied")
        return _FakeConnection()


def test_diagnose_connection_error_for_windows_socket_block() -> None:
    """Return a clear diagnosis for WinError 10013 connection failures."""
    error = OSError("[WinError 10013] Permission denied")

    diagnosis = settings._diagnose_connection_error(error)

    assert "WinError 10013" in diagnosis
    assert "database URL loaded correctly" in diagnosis


def test_diagnose_connection_error_for_generic_failure() -> None:
    """Fall back to the original error message for non-Windows failures."""
    error = RuntimeError("authentication failed")

    diagnosis = settings._diagnose_connection_error(error)

    assert diagnosis == "authentication failed"


def test_single_connection_retries_transient_failures(monkeypatch: MonkeyPatch) -> None:
    """Retry a transient database failure and return success on a later attempt."""
    engine = _RetryEngine(failures_before_success=2)
    monkeypatch.setattr(settings, "_get_connect_retries", lambda: 3)
    monkeypatch.setattr(settings.time, "sleep", lambda _: None)

    connected = settings._test_single_connection(engine, "Ecom")

    assert connected is True
    assert engine.attempts == 3
