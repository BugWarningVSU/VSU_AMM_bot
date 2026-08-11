from dataclasses import dataclass
from datetime import datetime


@dataclass
class Post:
    id: int | None
    source: str
    external_id: str
    text: str
    attachments: tuple[str, ...]
    published_at: datetime

    def __post_init__(self) -> None:
        if not self.source.strip():
            raise ValueError("Post source must not be empty")
        if not self.external_id.strip():
            raise ValueError("Post external ID must not be empty")
        if not isinstance(self.attachments, tuple):
            raise TypeError("Post attachments must be a tuple")

    def identity(self) -> tuple[str, str]:
        return self.source, self.external_id
