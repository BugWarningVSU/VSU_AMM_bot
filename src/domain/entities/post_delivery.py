from dataclasses import dataclass
from datetime import datetime, timedelta

from src.domain.exceptions.deliveries import DeliveryAlreadySentError
from src.domain.value_objects.delivery_status import DeliveryStatus


@dataclass
class PostDelivery:
    id: int | None
    post_id: int
    recipient_id: int
    status: DeliveryStatus
    attempts: int
    next_attempt_at: datetime
    sent_at: datetime | None = None
    last_error: str | None = None

    def __post_init__(self) -> None:
        if self.attempts < 0:
            raise ValueError("Delivery attempts must not be negative")
        if self.status == DeliveryStatus.SENT and self.sent_at is None:
            raise ValueError("Sent delivery must have a sent timestamp")
        if self.status != DeliveryStatus.SENT and self.sent_at is not None:
            raise ValueError("Unsent delivery must not have a sent timestamp")

    def mark_sent(self, now: datetime) -> None:
        self._ensure_not_sent()
        self.status = DeliveryStatus.SENT
        self.sent_at = now
        self.last_error = None

    def mark_failed(
        self,
        now: datetime,
        error: str,
        retry_delay: timedelta,
    ) -> None:
        self._ensure_not_sent()
        if not error.strip():
            raise ValueError("Delivery error must not be empty")
        if retry_delay < timedelta(0):
            raise ValueError("Retry delay must not be negative")

        self.status = DeliveryStatus.FAILED
        self.attempts += 1
        self.next_attempt_at = now + retry_delay
        self.last_error = error

    def can_be_retried(self, now: datetime, max_attempts: int) -> bool:
        if max_attempts <= 0:
            raise ValueError("Maximum delivery attempts must be positive")

        return (
            self.status != DeliveryStatus.SENT
            and self.attempts < max_attempts
            and now >= self.next_attempt_at
        )

    def _ensure_not_sent(self) -> None:
        if self.status == DeliveryStatus.SENT:
            raise DeliveryAlreadySentError("Post has already been delivered")
