from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import PlaylistVideo, TranscriptStatus


def load_playlist_items_fixture(path: str | Path) -> list[PlaylistVideo]:
    fixture_path = Path(path)
    payload = json.loads(fixture_path.read_text(encoding="utf-8"))

    items = payload.get("items") if isinstance(payload, dict) else payload
    if not isinstance(items, list):
        raise ValueError("Fixture must be a list or an object with an 'items' list.")

    playlist_title = payload.get("playlist_title") if isinstance(payload, dict) else None
    videos: list[PlaylistVideo] = []
    for index, item in enumerate(items):
        videos.append(_playlist_item_to_video(item, index, playlist_title))
    return videos


def _playlist_item_to_video(
    item: dict[str, Any],
    fallback_position: int,
    playlist_title: str | None,
) -> PlaylistVideo:
    snippet = item.get("snippet") or {}
    content_details = item.get("contentDetails") or {}
    resource_id = snippet.get("resourceId") or {}

    playlist_id = item.get("playlist_id") or snippet.get("playlistId")
    video_id = item.get("video_id") or resource_id.get("videoId") or content_details.get("videoId")
    title = item.get("title") or snippet.get("title")

    if not playlist_id:
        raise ValueError(f"Playlist item at index {fallback_position} is missing playlist_id.")
    if not video_id:
        raise ValueError(f"Playlist item at index {fallback_position} is missing video_id.")
    if not title:
        raise ValueError(f"Playlist item at index {fallback_position} is missing title.")

    transcript_status = _parse_transcript_status(item.get("transcript_status"))

    return PlaylistVideo(
        playlist_id=str(playlist_id),
        playlist_title=playlist_title or item.get("playlist_title"),
        video_id=str(video_id),
        title=str(title),
        channel_title=item.get("channel_title")
        or snippet.get("videoOwnerChannelTitle")
        or snippet.get("channelTitle"),
        description=item.get("description") or snippet.get("description"),
        published_at=item.get("published_at") or content_details.get("videoPublishedAt"),
        added_at=item.get("added_at") or snippet.get("publishedAt"),
        position=_parse_position(item.get("position", snippet.get("position")), fallback_position),
        thumbnail_url=_best_thumbnail_url(snippet.get("thumbnails") or item.get("thumbnails") or {}),
        transcript_status=transcript_status,
    )


def _parse_transcript_status(raw_status: object) -> TranscriptStatus:
    if raw_status is None:
        return TranscriptStatus.UNKNOWN

    try:
        return TranscriptStatus(str(raw_status))
    except ValueError as exc:
        allowed = ", ".join(status.value for status in TranscriptStatus)
        raise ValueError(f"Invalid transcript_status {raw_status!r}. Expected one of: {allowed}.") from exc


def _parse_position(raw_position: object, fallback_position: int) -> int:
    if raw_position is None:
        return fallback_position
    return int(raw_position)


def _best_thumbnail_url(thumbnails: dict[str, Any]) -> str | None:
    for key in ("maxres", "standard", "high", "medium", "default"):
        value = thumbnails.get(key)
        if isinstance(value, dict) and value.get("url"):
            return str(value["url"])
    return None
