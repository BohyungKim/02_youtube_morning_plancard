from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class TranscriptStatus(str, Enum):
    UNKNOWN = "UNKNOWN"
    AVAILABLE = "AVAILABLE"
    LOADED = "LOADED"
    NO_TRANSCRIPT = "NO_TRANSCRIPT"
    ERROR = "ERROR"


@dataclass(frozen=True)
class PlaylistVideo:
    playlist_id: str
    video_id: str
    title: str
    playlist_title: str | None = None
    channel_title: str | None = None
    description: str | None = None
    published_at: str | None = None
    added_at: str | None = None
    position: int | None = None
    thumbnail_url: str | None = None
    transcript_status: TranscriptStatus = TranscriptStatus.UNKNOWN


@dataclass(frozen=True)
class IngestionResult:
    db_path: str
    plancard_path: str
    playlist_count: int
    video_count: int
