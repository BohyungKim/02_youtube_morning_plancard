# Youtube Morning Idea Plancard

Local-first Python MVP for turning custom YouTube playlists into a morning learning and idea planning workflow.

## Current MVP

This first scaffold supports fixture-based playlist metadata ingestion only. It does not call the live YouTube API and it does not load transcript text.

Implemented workflow:

1. Load YouTube playlist item metadata from a fixture JSON file.
2. Normalize playlist/video records into SQLite.
3. Preserve transcript state without inventing transcript content.
4. Generate `outputs/morning_plancard.md` from local SQLite metadata.

## Constraints

- Use custom YouTube playlist IDs only.
- Do not use YouTube Watch Later.
- The first live metadata path will use public custom playlists plus a YouTube Data API key.
- Do not commit API keys, OAuth tokens, `.env`, or personal `config/playlists.yaml`.
- Do not hallucinate transcript content.
- Mark videos as `NO_TRANSCRIPT` only after transcript loading confirms no transcript is available.
- RAG answers must cite transcript chunk metadata: `video_title`, `video_id`, `start_time`, and `end_time`.
- Once John asks and receives an answer about a video from the plancard for a given day, hide that video from the remaining plancard queue for that day.
- Keep the system local-first with Python, SQLite, and local files.
- Keep the vector store replaceable. ChromaDB is allowed later, but the first MVP does not require it.
- Notion, Telegram, and notification integrations are later phases.

## Project Layout

```text
config/
  playlists.example.yaml
  categories.example.yaml
src/
  db.py
  ingest_playlists.py
  models.py
  plancard_generator.py
  youtube_client.py
tests/
  fixtures/sample_playlist_items.json
  test_ingest_playlists.py
```

Generated local files:

```text
data/youtube_morning.sqlite3
outputs/morning_plancard.md
```

## How to Run

Run tests:

```powershell
python -m pytest
```

Ingest fixture playlist metadata and generate a plancard:

```powershell
python -m src.ingest_playlists --fixture tests/fixtures/sample_playlist_items.json
```

Optional custom paths:

```powershell
python -m src.ingest_playlists --fixture tests/fixtures/sample_playlist_items.json --db-path data/dev.sqlite3 --plancard-output outputs/morning_plancard.md
```

## Next Phases

1. Load `config/playlists.yaml` and validate that every playlist is a custom playlist.
2. Add live public-playlist metadata ingestion with a YouTube Data API key.
3. Add transcript loading and persist `NO_TRANSCRIPT` only when transcript lookup confirms absence.
4. Add chunking and a replaceable vector store interface.
5. Add RAG Q&A with required chunk citations and daily video exclusion after an answered question.
6. Add Notion capture for answered questions, grounded answers, and citations.
7. Add richer morning plancard generation once transcripts and chunks exist.
