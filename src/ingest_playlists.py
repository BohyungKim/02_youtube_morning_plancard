from __future__ import annotations

import argparse
from pathlib import Path

from .db import DEFAULT_DB_PATH, connect, count_playlists, count_videos, initialize_schema, upsert_playlist_videos
from .models import IngestionResult
from .plancard_generator import DEFAULT_PLANCARD_PATH, generate_morning_plancard
from .youtube_client import load_playlist_items_fixture


def run_ingestion(
    fixture_path: str | Path,
    db_path: str | Path = DEFAULT_DB_PATH,
    plancard_output: str | Path = DEFAULT_PLANCARD_PATH,
) -> IngestionResult:
    videos = load_playlist_items_fixture(fixture_path)

    with connect(db_path) as conn:
        initialize_schema(conn)
        upsert_playlist_videos(conn, videos, source="fixture")
        plancard_path = generate_morning_plancard(conn, plancard_output)
        playlist_count = count_playlists(conn)
        video_count = count_videos(conn)

    return IngestionResult(
        db_path=str(Path(db_path)),
        plancard_path=str(plancard_path),
        playlist_count=playlist_count,
        video_count=video_count,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Ingest YouTube playlist metadata into local SQLite.")
    parser.add_argument(
        "--fixture",
        required=True,
        help="Path to a fixture JSON file shaped like a YouTube playlistItems response.",
    )
    parser.add_argument(
        "--db-path",
        default=str(DEFAULT_DB_PATH),
        help=f"SQLite database path. Default: {DEFAULT_DB_PATH}",
    )
    parser.add_argument(
        "--plancard-output",
        default=str(DEFAULT_PLANCARD_PATH),
        help=f"Morning plancard output path. Default: {DEFAULT_PLANCARD_PATH}",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    result = run_ingestion(
        fixture_path=args.fixture,
        db_path=args.db_path,
        plancard_output=args.plancard_output,
    )

    print(f"Ingested {result.video_count} videos across {result.playlist_count} playlists.")
    print(f"SQLite database: {result.db_path}")
    print(f"Morning plancard: {result.plancard_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
