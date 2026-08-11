from dataclasses import dataclass, field
from datetime import datetime

from src.domain.exceptions.queues import (
    InvalidQueuePositionError,
    QueueClosedError,
    UserAlreadyInQueueError,
    UserNotInQueueError,
)
from src.domain.value_objects.queue_status import QueueStatus
from src.domain.value_objects.student_group import StudentGroup


@dataclass
class QueueMember:
    user_id: int
    position: int
    joined_at: datetime

    def __post_init__(self) -> None:
        if self.position < 1:
            raise InvalidQueuePositionError("Queue position must be positive")


@dataclass
class Queue:
    id: int | None
    name: str
    group: StudentGroup
    created_by: int
    created_at: datetime
    closes_at: datetime
    status: QueueStatus = QueueStatus.OPEN
    members: list[QueueMember] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Queue name must not be empty")
        if self.closes_at <= self.created_at:
            raise ValueError("Queue closing time must be after creation time")
        if len({member.user_id for member in self.members}) != len(self.members):
            raise UserAlreadyInQueueError("Queue contains duplicate members")

        self._reindex_positions()

    def join(self, user_id: int, now: datetime) -> None:
        if self.is_expired(now):
            self.status = QueueStatus.CLOSED
        self._ensure_open()
        if self._find_member(user_id) is not None:
            raise UserAlreadyInQueueError("User is already in the queue")

        self.members.append(
            QueueMember(
                user_id=user_id,
                position=len(self.members) + 1,
                joined_at=now,
            )
        )

    def leave(self, user_id: int) -> None:
        self._ensure_open()
        index = self._member_index(user_id)
        self.members.pop(index)
        self._reindex_positions()

    def move_up(self, user_id: int) -> None:
        self._ensure_open()
        index = self._member_index(user_id)
        if index == 0:
            raise InvalidQueuePositionError("First queue member cannot move up")

        self.members[index - 1], self.members[index] = (
            self.members[index],
            self.members[index - 1],
        )
        self._reindex_positions()

    def move_down(self, user_id: int) -> None:
        self._ensure_open()
        index = self._member_index(user_id)
        if index == len(self.members) - 1:
            raise InvalidQueuePositionError("Last queue member cannot move down")

        self.members[index], self.members[index + 1] = (
            self.members[index + 1],
            self.members[index],
        )
        self._reindex_positions()

    def close(self, now: datetime) -> None:
        if self.is_expired(now):
            self.status = QueueStatus.CLOSED

    def is_expired(self, now: datetime) -> bool:
        return now >= self.closes_at

    def _ensure_open(self) -> None:
        if self.status == QueueStatus.CLOSED:
            raise QueueClosedError("Queue is closed")

    def _find_member(self, user_id: int) -> QueueMember | None:
        return next(
            (member for member in self.members if member.user_id == user_id),
            None,
        )

    def _member_index(self, user_id: int) -> int:
        for index, member in enumerate(self.members):
            if member.user_id == user_id:
                return index
        raise UserNotInQueueError("User is not in the queue")

    def _reindex_positions(self) -> None:
        for position, member in enumerate(self.members, start=1):
            member.position = position
