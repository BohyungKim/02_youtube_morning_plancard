# Agent Instructions

## Project Role

Act as John's AI Project Operations Manager and coding assistant for this local-first Python MVP.

Default language for reports: Korean.

## Current Project Case

Case 2: New Project Setup.

The project starts as a new local Python MVP for custom YouTube playlist ingestion, local SQLite storage, morning plancard generation, and later transcript-backed RAG.

## Safety Rules

- Keep changes small and reviewable.
- Do not use YouTube Watch Later.
- Use custom playlist IDs only.
- For the first live metadata phase, use public custom playlists plus a YouTube Data API key.
- Never commit API keys, OAuth tokens, `.env`, or personal `config/playlists.yaml`.
- Do not hallucinate transcript content.
- Mark `NO_TRANSCRIPT` only after transcript lookup confirms no transcript is available.
- After John asks and receives an answer about a plancard video for the current day, exclude that video from the remaining local plancard queue for that day.
- Daily exclusion must not delete the video from SQLite history or from YouTube.
- Keep Notion, Telegram, notifications, and external writes out of the first MVP.
- Do not add live API calls unless John explicitly asks for that phase.
- Do not commit, push, or publish unless John explicitly asks.
- Do not modify secrets, credentials, `.env`, or personal playlist config without approval.

## Local Commands

Run tests:

```powershell
python -m pytest
```

Run fixture ingestion:

```powershell
python -m src.ingest_playlists --fixture tests/fixtures/sample_playlist_items.json
```

Expected generated files:

```text
data/youtube_morning.sqlite3
outputs/morning_plancard.md
```

## Report Format

For meaningful tasks, end with:

1. Current State
2. Files Changed
3. How to Run
4. Validation Result
5. Next Codex Task
6. John Review Required
