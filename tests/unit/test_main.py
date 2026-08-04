"""Smoke tests for the application entry point."""

from src.main import main


def test_main_returns_without_starting_external_services() -> None:
    assert main() is None
