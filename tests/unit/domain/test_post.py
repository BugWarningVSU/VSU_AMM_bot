from datetime import UTC, datetime

import pytest

from src.domain.entities.post import Post


def test_post_identity_consists_of_source_and_external_id() -> None:
    post = Post(
        id=None,
        source="vk",
        external_id="12345",
        text="Новая публикация",
        attachments=(),
        published_at=datetime(2026, 8, 11, 12, 0, tzinfo=UTC),
    )

    assert post.identity() == ("vk", "12345")


@pytest.mark.parametrize("source", ["", "   "])
def test_post_rejects_empty_source(source: str) -> None:
    with pytest.raises(ValueError, match="source"):
        Post(
            id=None,
            source=source,
            external_id="12345",
            text="Новая публикация",
            attachments=(),
            published_at=datetime(2026, 8, 11, 12, 0, tzinfo=UTC),
        )


@pytest.mark.parametrize("external_id", ["", "   "])
def test_post_rejects_empty_external_id(external_id: str) -> None:
    with pytest.raises(ValueError, match="external ID"):
        Post(
            id=None,
            source="vk",
            external_id=external_id,
            text="Новая публикация",
            attachments=(),
            published_at=datetime(2026, 8, 11, 12, 0, tzinfo=UTC),
        )


def test_post_stores_attachments_as_immutable_tuple() -> None:
    attachments = (
        "https://example.com/photo-1.jpg",
        "https://example.com/photo-2.jpg",
    )

    post = Post(
        id=None,
        source="vk",
        external_id="12345",
        text="Новая публикация",
        attachments=attachments,
        published_at=datetime(2026, 8, 11, 12, 0, tzinfo=UTC),
    )

    assert post.attachments == attachments
    assert isinstance(post.attachments, tuple)


def test_post_rejects_mutable_attachments() -> None:
    with pytest.raises(TypeError, match="tuple"):
        Post(
            id=None,
            source="vk",
            external_id="12345",
            text="Новая публикация",
            attachments=[],  # type: ignore[arg-type]
            published_at=datetime(2026, 8, 11, 12, 0, tzinfo=UTC),
        )
