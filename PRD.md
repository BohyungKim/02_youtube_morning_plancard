# PRD: Youtube Morning Idea Plancard

## Goal

Build a local-first Python MVP that turns John's custom YouTube playlists into a morning learning and idea RAG system.

## Target User

John, using local files and a local SQLite database to prepare morning learning prompts and later ask grounded questions over saved transcript chunks.

## Core Workflow

1. Read custom YouTube playlist IDs from `config/playlists.yaml`.
2. Ingest playlist video metadata into SQLite.
3. Load transcripts when available.
4. Chunk transcript text with stable chunk metadata.
5. Index chunks in a replaceable local vector store.
6. Generate `outputs/morning_plancard.md`.
7. Answer RAG questions using transcript chunks with citations.
8. Mark videos as handled for the day after John asks and receives an answer about that video from the plancard.
9. Capture answered questions, grounded answers, and citations into Notion in a later integration phase.

## MVP Scope

The first deliverable is fixture-based playlist metadata ingestion into SQLite:

- Fixture input: `tests/fixtures/sample_playlist_items.json`
- Database output: `data/youtube_morning.sqlite3`
- User-facing output: `outputs/morning_plancard.md`
- Tests: fixture parsing, SQLite ingestion, idempotent upsert, plancard generation

## Non-Goals For First Deliverable

- Live YouTube API calls
- Transcript downloading
- Embeddings
- ChromaDB setup
- RAG answer generation
- Notion updates
- Telegram or notifications
- Watch Later playlist support

## Product Requirements

- The system must only accept custom playlist IDs.
- The system must never rely on YouTube Watch Later.
- The first live metadata implementation should use public custom playlists plus a YouTube Data API key.
- API keys must come from local environment or ignored local config, never committed files.
- Transcript content must not be invented.
- Transcript status must separate `UNKNOWN` from `NO_TRANSCRIPT`.
- `NO_TRANSCRIPT` means transcript lookup was attempted and none was available.
- RAG answers must cite `video_title`, `video_id`, `start_time`, and `end_time`.
- A video that has a plancard-driven answered question for the current local day should be excluded from the remaining plancard queue for that day.
- Excluding a video from a daily plancard queue must not delete it from SQLite, the YouTube playlist, or historical records.
- Notion capture should store the user question, answer, citation metadata, source video, and capture status.
- All primary state must be local and inspectable.

## Success Criteria

- `python -m pytest` passes.
- `python -m src.ingest_playlists --fixture tests/fixtures/sample_playlist_items.json` ingests fixture videos into SQLite.
- `outputs/morning_plancard.md` is generated from fixture data.
- The implementation leaves a clear path for transcript, chunking, vector indexing, and RAG layers.
