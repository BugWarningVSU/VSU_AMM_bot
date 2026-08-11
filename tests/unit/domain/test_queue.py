from datetime import UTC, datetime, timedelta

import pytest

from src.domain.entities.queue import Queue, QueueMember
from src.domain.exceptions.queues import (
    InvalidQueuePositionError,
    QueueClosedError,
    UserAlreadyInQueueError,
    UserNotInQueueError,
)
from src.domain.value_objects.queue_status import QueueStatus
from src.domain.value_objects.student_group import StudentGroup

CREATED_AT = datetime(2026, 8, 11, 12, 0, tzinfo=UTC)
CLOSES_AT = CREATED_AT + timedelta(hours=1)


@pytest.fixture
def queue() -> Queue:
    return Queue(
        id=None,
        name="Экзамен",
        group=StudentGroup(course=2, direction="ПИ", number="1"),
        created_by=100,
        created_at=CREATED_AT,
        closes_at=CLOSES_AT,
    )


def test_user_joins_end_of_queue(queue: Queue) -> None:
    queue.join(user_id=101, now=CREATED_AT)
    queue.join(user_id=102, now=CREATED_AT + timedelta(minutes=1))

    assert [(member.user_id, member.position) for member in queue.members] == [
        (101, 1),
        (102, 2),
    ]
    assert queue.members[1].joined_at == CREATED_AT + timedelta(minutes=1)


def test_user_cannot_join_twice(queue: Queue) -> None:
    queue.join(user_id=101, now=CREATED_AT)

    with pytest.raises(UserAlreadyInQueueError):
        queue.join(user_id=101, now=CREATED_AT)


def test_user_cannot_join_closed_queue(queue: Queue) -> None:
    queue.status = QueueStatus.CLOSED

    with pytest.raises(QueueClosedError):
        queue.join(user_id=101, now=CREATED_AT)


def test_expired_queue_closes_when_user_attempts_to_join(queue: Queue) -> None:
    with pytest.raises(QueueClosedError):
        queue.join(user_id=101, now=CLOSES_AT)

    assert queue.status == QueueStatus.CLOSED


def test_user_leaves_queue_and_positions_are_recalculated(queue: Queue) -> None:
    queue.join(user_id=101, now=CREATED_AT)
    queue.join(user_id=102, now=CREATED_AT)
    queue.join(user_id=103, now=CREATED_AT)

    queue.leave(user_id=102)

    assert [(member.user_id, member.position) for member in queue.members] == [
        (101, 1),
        (103, 2),
    ]


def test_missing_user_cannot_leave_queue(queue: Queue) -> None:
    with pytest.raises(UserNotInQueueError):
        queue.leave(user_id=101)


def test_user_moves_up_by_one_position(queue: Queue) -> None:
    queue.join(user_id=101, now=CREATED_AT)
    queue.join(user_id=102, now=CREATED_AT)

    queue.move_up(user_id=102)

    assert [(member.user_id, member.position) for member in queue.members] == [
        (102, 1),
        (101, 2),
    ]


def test_first_user_cannot_move_up(queue: Queue) -> None:
    queue.join(user_id=101, now=CREATED_AT)

    with pytest.raises(InvalidQueuePositionError):
        queue.move_up(user_id=101)


def test_user_moves_down_by_one_position(queue: Queue) -> None:
    queue.join(user_id=101, now=CREATED_AT)
    queue.join(user_id=102, now=CREATED_AT)

    queue.move_down(user_id=101)

    assert [(member.user_id, member.position) for member in queue.members] == [
        (102, 1),
        (101, 2),
    ]


def test_last_user_cannot_move_down(queue: Queue) -> None:
    queue.join(user_id=101, now=CREATED_AT)

    with pytest.raises(InvalidQueuePositionError):
        queue.move_down(user_id=101)


@pytest.mark.parametrize("operation", ["leave", "move_up", "move_down"])
def test_closed_queue_cannot_be_changed(queue: Queue, operation: str) -> None:
    queue.join(user_id=101, now=CREATED_AT)
    queue.status = QueueStatus.CLOSED

    with pytest.raises(QueueClosedError):
        getattr(queue, operation)(user_id=101)


def test_queue_closes_at_deadline(queue: Queue) -> None:
    queue.close(now=CLOSES_AT)

    assert queue.status == QueueStatus.CLOSED


def test_queue_stays_open_before_deadline(queue: Queue) -> None:
    queue.close(now=CLOSES_AT - timedelta(microseconds=1))

    assert queue.status == QueueStatus.OPEN


def test_queue_expiration_starts_at_deadline(queue: Queue) -> None:
    assert not queue.is_expired(CLOSES_AT - timedelta(microseconds=1))
    assert queue.is_expired(CLOSES_AT)


def test_queue_rejects_invalid_lifetime() -> None:
    with pytest.raises(ValueError, match="closing time"):
        Queue(
            id=None,
            name="Экзамен",
            group=StudentGroup(course=2, direction="ПИ", number="1"),
            created_by=100,
            created_at=CREATED_AT,
            closes_at=CREATED_AT,
        )


def test_queue_rejects_empty_name() -> None:
    with pytest.raises(ValueError, match="name"):
        Queue(
            id=None,
            name="   ",
            group=StudentGroup(course=2, direction="ПИ", number="1"),
            created_by=100,
            created_at=CREATED_AT,
            closes_at=CLOSES_AT,
        )


def test_queue_rejects_duplicate_initial_members() -> None:
    members = [
        QueueMember(user_id=101, position=1, joined_at=CREATED_AT),
        QueueMember(user_id=101, position=2, joined_at=CREATED_AT),
    ]

    with pytest.raises(UserAlreadyInQueueError):
        Queue(
            id=None,
            name="Экзамен",
            group=StudentGroup(course=2, direction="ПИ", number="1"),
            created_by=100,
            created_at=CREATED_AT,
            closes_at=CLOSES_AT,
            members=members,
        )
