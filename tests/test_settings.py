"""Tests for connection-setting helpers."""

from config import settings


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
