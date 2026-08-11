from datetime import UTC, datetime, timedelta

import pytest

from src.domain.entities.post_delivery import PostDelivery
from src.domain.exceptions.deliveries import DeliveryAlreadySentError
from src.domain.value_objects.delivery_status import DeliveryStatus

NOW = datetime(2026, 8, 11, 12, 0, tzinfo=UTC)


@pytest.fixture
def pending_delivery() -> PostDelivery:
    return PostDelivery(
        id=None,
        post_id=42,
        recipient_id=1001,
        status=DeliveryStatus.PENDING,
        attempts=0,
        next_attempt_at=NOW,
    )


def test_mark_sent_completes_delivery(pending_delivery: PostDelivery) -> None:
    pending_delivery.mark_sent(NOW)

    assert pending_delivery.status == DeliveryStatus.SENT
    assert pending_delivery.sent_at == NOW
    assert pending_delivery.last_error is None


def test_mark_sent_clears_previous_error() -> None:
    delivery = PostDelivery(
        id=1,
        post_id=42,
        recipient_id=1001,
        status=DeliveryStatus.FAILED,
        attempts=1,
        next_attempt_at=NOW,
        last_error="Temporary network error",
    )

    delivery.mark_sent(NOW)

    assert delivery.status == DeliveryStatus.SENT
    assert delivery.last_error is None


def test_sent_delivery_cannot_be_marked_sent_again(
    pending_delivery: PostDelivery,
) -> None:
    pending_delivery.mark_sent(NOW)

    with pytest.raises(DeliveryAlreadySentError):
        pending_delivery.mark_sent(NOW)


def test_sent_delivery_cannot_be_marked_failed(
    pending_delivery: PostDelivery,
) -> None:
    pending_delivery.mark_sent(NOW)

    with pytest.raises(DeliveryAlreadySentError):
        pending_delivery.mark_failed(
            now=NOW,
            error="Unexpected error",
            retry_delay=timedelta(minutes=5),
        )


def test_mark_failed_schedules_retry(pending_delivery: PostDelivery) -> None:
    retry_delay = timedelta(minutes=5)

    pending_delivery.mark_failed(
        now=NOW,
        error="Temporary network error",
        retry_delay=retry_delay,
    )

    assert pending_delivery.status == DeliveryStatus.FAILED
    assert pending_delivery.attempts == 1
    assert pending_delivery.next_attempt_at == NOW + retry_delay
    assert pending_delivery.last_error == "Temporary network error"


def test_each_failure_increases_attempt_count(
    pending_delivery: PostDelivery,
) -> None:
    pending_delivery.mark_failed(NOW, "First error", timedelta(minutes=1))
    pending_delivery.mark_failed(NOW, "Second error", timedelta(minutes=2))

    assert pending_delivery.attempts == 2
    assert pending_delivery.last_error == "Second error"


def test_delivery_cannot_be_retried_before_next_attempt(
    pending_delivery: PostDelivery,
) -> None:
    pending_delivery.mark_failed(NOW, "Temporary error", timedelta(minutes=5))

    assert not pending_delivery.can_be_retried(
        now=NOW + timedelta(minutes=4),
        max_attempts=3,
    )


def test_delivery_can_be_retried_at_next_attempt(
    pending_delivery: PostDelivery,
) -> None:
    pending_delivery.mark_failed(NOW, "Temporary error", timedelta(minutes=5))

    assert pending_delivery.can_be_retried(
        now=NOW + timedelta(minutes=5),
        max_attempts=3,
    )


def test_delivery_cannot_be_retried_after_maximum_attempts() -> None:
    delivery = PostDelivery(
        id=1,
        post_id=42,
        recipient_id=1001,
        status=DeliveryStatus.FAILED,
        attempts=3,
        next_attempt_at=NOW,
        last_error="Temporary error",
    )

    assert not delivery.can_be_retried(now=NOW, max_attempts=3)


def test_sent_delivery_cannot_be_retried(
    pending_delivery: PostDelivery,
) -> None:
    pending_delivery.mark_sent(NOW)

    assert not pending_delivery.can_be_retried(now=NOW, max_attempts=3)


def test_delivery_rejects_negative_attempt_count() -> None:
    with pytest.raises(ValueError, match="attempts"):
        PostDelivery(
            id=None,
            post_id=42,
            recipient_id=1001,
            status=DeliveryStatus.PENDING,
            attempts=-1,
            next_attempt_at=NOW,
        )


def test_delivery_rejects_negative_retry_delay(
    pending_delivery: PostDelivery,
) -> None:
    with pytest.raises(ValueError, match="Retry delay"):
        pending_delivery.mark_failed(
            now=NOW,
            error="Temporary error",
            retry_delay=timedelta(seconds=-1),
        )


def test_delivery_rejects_empty_error(
    pending_delivery: PostDelivery,
) -> None:
    with pytest.raises(ValueError, match="error"):
        pending_delivery.mark_failed(
            now=NOW,
            error="   ",
            retry_delay=timedelta(minutes=1),
        )


def test_sent_delivery_requires_sent_timestamp() -> None:
    with pytest.raises(ValueError, match="sent timestamp"):
        PostDelivery(
            id=1,
            post_id=42,
            recipient_id=1001,
            status=DeliveryStatus.SENT,
            attempts=0,
            next_attempt_at=NOW,
        )
