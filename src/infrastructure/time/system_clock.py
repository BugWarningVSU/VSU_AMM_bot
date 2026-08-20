"""System clock implementation."""

from datetime import datetime, timezone

from src.application.ports.time.clock import Clock


class SystemClock(Clock):
    """Return the current time in UTC."""

    def now(self) -> datetime:
        """Return the current timezone-aware UTC datetime."""

        return datetime.now(timezone.utc)