from pathlib import Path

from src.db import connect, count_playlists, count_videos
from src.ingest_playlists import run_ingestion
from src.models import TranscriptStatus
from src.youtube_client import load_playlist_items_fixture


FIXTURE_PATH = Path("tests/fixtures/sample_playlist_items.json")


def test_load_playlist_items_fixture_normalizes_youtube_shape():
    videos = load_playlist_items_fixture(FIXTURE_PATH)

    assert len(videos) == 3
    assert videos[0].playlist_id == "PL_CUSTOM_MORNING_LEARNING"
    assert videos[0].video_id == "VID_MORNING_001"
    assert videos[0].title == "Building a Better Morning Learning System"
    assert videos[0].position == 0
    assert videos[0].transcript_status == TranscriptStatus.UNKNOWN
    assert videos[2].transcript_status == TranscriptStatus.NO_TRANSCRIPT


def test_run_ingestion_writes_sqlite_and_plancard(tmp_path):
    db_path = tmp_path / "youtube_morning.sqlite3"
    plancard_path = tmp_path / "morning_plancard.md"

    result = run_ingestion(FIXTURE_PATH, db_path=db_path, plancard_output=plancard_path)

    assert result.playlist_count == 2
    assert result.video_count == 3
    assert db_path.exists()
    assert plancard_path.exists()

    with connect(db_path) as conn:
        assert count_playlists(conn) == 2
        assert count_videos(conn) == 3
        rows = conn.execute(
            """
            SELECT v.video_id, v.transcript_status, pv.position
            FROM videos v
            JOIN playlist_videos pv ON pv.video_id = v.video_id
            ORDER BY pv.playlist_id, pv.position
            """
        ).fetchall()

    assert rows[0]["video_id"] == "VID_NO_TRANSCRIPT_003"
    assert rows[0]["transcript_status"] == "NO_TRANSCRIPT"
    assert {row["transcript_status"] for row in rows} == {"UNKNOWN", "NO_TRANSCRIPT"}

    plancard_text = plancard_path.read_text(encoding="utf-8")
    assert "Morning Idea Plancard" in plancard_text
    assert "Building a Better Morning Learning System" in plancard_text
    assert "Transcript summary: unavailable until transcript loading is implemented" in plancard_text


def test_run_ingestion_is_idempotent(tmp_path):
    db_path = tmp_path / "youtube_morning.sqlite3"
    plancard_path = tmp_path / "morning_plancard.md"

    first = run_ingestion(FIXTURE_PATH, db_path=db_path, plancard_output=plancard_path)
    second = run_ingestion(FIXTURE_PATH, db_path=db_path, plancard_output=plancard_path)

    assert first.playlist_count == second.playlist_count == 2
    assert first.video_count == second.video_count == 3

    with connect(db_path) as conn:
        relationships = conn.execute("SELECT COUNT(*) FROM playlist_videos").fetchone()[0]

    assert relationships == 3
