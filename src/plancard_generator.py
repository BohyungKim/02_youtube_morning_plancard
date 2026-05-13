from __future__ import annotations

import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from .db import count_playlists, count_videos, list_plancard_videos


DEFAULT_PLANCARD_PATH = Path("outputs/morning_plancard.md")


def generate_morning_plancard(
    conn: sqlite3.Connection,
    output_path: str | Path = DEFAULT_PLANCARD_PATH,
) -> Path:
    path = Path(output_path)
    if path.parent:
        path.parent.mkdir(parents=True, exist_ok=True)

    rows = list_plancard_videos(conn)
    generated_at = datetime.now(UTC).replace(microsecond=0).isoformat()
    lines = [
        "# Morning Idea Plancard",
        "",
        f"Generated at: `{generated_at}`",
        "",
        "## Local Source Summary",
        "",
        f"- Playlists: {count_playlists(conn)}",
        f"- Videos: {count_videos(conn)}",
        "- Transcript content: not loaded in this MVP step",
        "",
        "## Morning Queue",
        "",
    ]

    if not rows:
        lines.extend(
            [
                "No playlist videos are available yet.",
                "",
            ]
        )
    else:
        for index, row in enumerate(rows, start=1):
            playlist_label = row["playlist_title"] or row["playlist_id"]
            channel = row["channel_title"] or "Unknown channel"
            lines.extend(
                [
                    f"{index}. **{row['title']}**",
                    f"   - Playlist: {playlist_label}",
                    f"   - Video ID: `{row['video_id']}`",
                    f"   - Channel: {channel}",
                    f"   - Transcript status: `{row['transcript_status']}`",
                    "   - Transcript summary: unavailable until transcript loading is implemented",
                    "",
                ]
            )

    lines.extend(
        [
            "## RAG Readiness",
            "",
            "RAG answers are not enabled yet. Future answers must cite transcript chunks with video title, video ID, start time, and end time.",
            "",
        ]
    )

    path.write_text("\n".join(lines), encoding="utf-8")
    return path
