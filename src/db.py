from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable

from .models import PlaylistVideo, TranscriptStatus


DEFAULT_DB_PATH = Path("data/youtube_morning.sqlite3")


def connect(db_path: str | Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    path = Path(db_path)
    if path.parent:
        path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS playlists (
            playlist_id TEXT PRIMARY KEY,
            title TEXT,
            source TEXT NOT NULL DEFAULT 'fixture',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS videos (
            video_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            channel_title TEXT,
            description TEXT,
            published_at TEXT,
            thumbnail_url TEXT,
            transcript_status TEXT NOT NULL DEFAULT 'UNKNOWN'
                CHECK (transcript_status IN ('UNKNOWN', 'AVAILABLE', 'LOADED', 'NO_TRANSCRIPT', 'ERROR')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS playlist_videos (
            playlist_id TEXT NOT NULL REFERENCES playlists(playlist_id) ON DELETE CASCADE,
            video_id TEXT NOT NULL REFERENCES videos(video_id) ON DELETE CASCADE,
            position INTEGER,
            added_at TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (playlist_id, video_id)
        );

        CREATE INDEX IF NOT EXISTS idx_playlist_videos_position
            ON playlist_videos (playlist_id, position);
        """
    )
    conn.commit()


def upsert_playlist_videos(
    conn: sqlite3.Connection,
    videos: Iterable[PlaylistVideo],
    source: str = "fixture",
) -> None:
    for video in videos:
        _validate_transcript_status(video.transcript_status)
        conn.execute(
            """
            INSERT INTO playlists (playlist_id, title, source)
            VALUES (?, ?, ?)
            ON CONFLICT(playlist_id) DO UPDATE SET
                title = COALESCE(excluded.title, playlists.title),
                source = excluded.source,
                updated_at = CURRENT_TIMESTAMP
            """,
            (video.playlist_id, video.playlist_title, source),
        )
        conn.execute(
            """
            INSERT INTO videos (
                video_id,
                title,
                channel_title,
                description,
                published_at,
                thumbnail_url,
                transcript_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(video_id) DO UPDATE SET
                title = excluded.title,
                channel_title = excluded.channel_title,
                description = excluded.description,
                published_at = excluded.published_at,
                thumbnail_url = excluded.thumbnail_url,
                transcript_status = excluded.transcript_status,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                video.video_id,
                video.title,
                video.channel_title,
                video.description,
                video.published_at,
                video.thumbnail_url,
                video.transcript_status.value,
            ),
        )
        conn.execute(
            """
            INSERT INTO playlist_videos (playlist_id, video_id, position, added_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(playlist_id, video_id) DO UPDATE SET
                position = excluded.position,
                added_at = excluded.added_at,
                updated_at = CURRENT_TIMESTAMP
            """,
            (video.playlist_id, video.video_id, video.position, video.added_at),
        )
    conn.commit()


def count_playlists(conn: sqlite3.Connection) -> int:
    return int(conn.execute("SELECT COUNT(*) FROM playlists").fetchone()[0])


def count_videos(conn: sqlite3.Connection) -> int:
    return int(conn.execute("SELECT COUNT(*) FROM videos").fetchone()[0])


def list_plancard_videos(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    return list(
        conn.execute(
            """
            SELECT
                p.playlist_id,
                p.title AS playlist_title,
                v.video_id,
                v.title,
                v.channel_title,
                v.transcript_status,
                pv.position,
                pv.added_at
            FROM playlist_videos pv
            JOIN playlists p ON p.playlist_id = pv.playlist_id
            JOIN videos v ON v.video_id = pv.video_id
            ORDER BY p.playlist_id ASC, pv.position ASC, v.title ASC
            """
        ).fetchall()
    )


def _validate_transcript_status(status: TranscriptStatus) -> None:
    if not isinstance(status, TranscriptStatus):
        raise ValueError(f"Invalid transcript status: {status!r}")
