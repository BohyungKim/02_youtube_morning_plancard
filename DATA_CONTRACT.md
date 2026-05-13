# Data Contract

This document defines the local-first contracts for playlist metadata, transcripts, chunks, vector indexing, morning plancards, and RAG answers.

## Live Metadata Source

The first live metadata ingestion path will read public custom playlists with a YouTube Data API key.

Rules:

- Use custom playlist IDs from `config/playlists.yaml`.
- Do not use YouTube Watch Later.
- Do not store API keys in committed files.
- Keep `config/playlists.yaml` local-only and ignored.
- Preserve fixture ingestion as the first test path.

## Transcript Status

Allowed values:

- `UNKNOWN`: transcript lookup has not run yet.
- `AVAILABLE`: transcript lookup found transcript data, but chunking may not be complete.
- `LOADED`: transcript text has been loaded and persisted.
- `NO_TRANSCRIPT`: transcript lookup ran and no transcript was available.
- `ERROR`: transcript lookup failed for a reason other than confirmed absence.

Do not mark a video as `NO_TRANSCRIPT` until transcript lookup has actually confirmed absence.

## SQLite Tables

### `playlists`

| Column | Type | Notes |
| --- | --- | --- |
| `playlist_id` | TEXT PRIMARY KEY | Custom YouTube playlist ID only |
| `title` | TEXT | Human-readable playlist label when available |
| `source` | TEXT | `fixture`, `config`, or future source |
| `created_at` | TEXT | SQLite timestamp |
| `updated_at` | TEXT | SQLite timestamp |

### `videos`

| Column | Type | Notes |
| --- | --- | --- |
| `video_id` | TEXT PRIMARY KEY | YouTube video ID |
| `title` | TEXT NOT NULL | Video title from playlist metadata |
| `channel_title` | TEXT | Owner/channel title when available |
| `description` | TEXT | Metadata description only |
| `published_at` | TEXT | Video publish timestamp when available |
| `thumbnail_url` | TEXT | Best available thumbnail URL |
| `transcript_status` | TEXT NOT NULL | See transcript status contract |
| `created_at` | TEXT | SQLite timestamp |
| `updated_at` | TEXT | SQLite timestamp |

### `playlist_videos`

| Column | Type | Notes |
| --- | --- | --- |
| `playlist_id` | TEXT | Foreign key to `playlists` |
| `video_id` | TEXT | Foreign key to `videos` |
| `position` | INTEGER | Playlist position when available |
| `added_at` | TEXT | Playlist item timestamp when available |
| `created_at` | TEXT | SQLite timestamp |
| `updated_at` | TEXT | SQLite timestamp |

Primary key: `playlist_id`, `video_id`

### `transcript_chunks` Future Contract

| Column | Type | Notes |
| --- | --- | --- |
| `chunk_id` | TEXT PRIMARY KEY | Stable local chunk ID |
| `video_id` | TEXT | Foreign key to `videos` |
| `chunk_index` | INTEGER | Zero-based chunk order |
| `start_time` | REAL | Seconds from video start |
| `end_time` | REAL | Seconds from video start |
| `text` | TEXT | Actual transcript text only |
| `metadata_json` | TEXT | JSON metadata for citations and retrieval |

Required citation metadata:

- `video_title`
- `video_id`
- `start_time`
- `end_time`

### `daily_video_interactions` Future Contract

Tracks whether a plancard video has already produced an answered question for a local day.

| Column | Type | Notes |
| --- | --- | --- |
| `interaction_id` | TEXT PRIMARY KEY | Stable local interaction ID |
| `activity_date` | TEXT | Local date in `YYYY-MM-DD` |
| `video_id` | TEXT | Foreign key to `videos` |
| `question` | TEXT | John's question |
| `answer_id` | TEXT | Optional foreign key to `rag_answers` |
| `answered_at` | TEXT | Timestamp when an answer was produced |
| `created_at` | TEXT | SQLite timestamp |

Plancard generation should exclude a video when a row exists for the same local `activity_date`, same `video_id`, and a non-null `answered_at`.

This exclusion only hides the video from the daily plancard queue. It must not remove the video from the playlist, delete transcript chunks, or erase history.

### `rag_answers` Future Contract

Stores grounded answers and citation payloads.

| Column | Type | Notes |
| --- | --- | --- |
| `answer_id` | TEXT PRIMARY KEY | Stable local answer ID |
| `video_id` | TEXT | Primary source video when the question is video-specific |
| `question` | TEXT | John's question |
| `answer` | TEXT | Grounded answer text |
| `citations_json` | TEXT | JSON array of required transcript citations |
| `notion_status` | TEXT | `NOT_REQUESTED`, `PENDING`, `SYNCED`, or `ERROR` |
| `notion_page_id` | TEXT | Notion page/block ID after successful sync |
| `created_at` | TEXT | SQLite timestamp |

The local database remains the source of truth. Notion sync is a later external integration and should be retryable.

## Fixture Playlist Item Contract

The fixture mirrors the YouTube `playlistItems.list` response shape:

```json
{
  "items": [
    {
      "snippet": {
        "playlistId": "PL_CUSTOM_MORNING_LEARNING",
        "position": 0,
        "title": "Example video title",
        "resourceId": {
          "videoId": "VIDEO_ID"
        }
      },
      "contentDetails": {
        "videoPublishedAt": "2026-01-01T00:00:00Z"
      }
    }
  ]
}
```

Fixture files may include a top-level `playlist_title` for local display. They must not include invented transcript text.

## Morning Plancard Contract

`outputs/morning_plancard.md` is generated from local SQLite records.

The first MVP plancard may include:

- generation timestamp
- playlist/video counts
- video title
- video ID
- channel title
- transcript status

Until transcript chunks exist, the plancard must not summarize transcript content.

If a video already has an answered plancard question for the current local day, do not include it in the remaining queue for that day.

## RAG Answer Contract Future Phase

Every RAG answer must include citations for each transcript-derived claim:

```json
{
  "answer": "Grounded answer text.",
  "citations": [
    {
      "video_title": "Example video title",
      "video_id": "VIDEO_ID",
      "start_time": 12.4,
      "end_time": 28.9
    }
  ]
}
```

If no cited transcript chunks support the answer, return an insufficient-evidence response instead of guessing.

## Notion Capture Contract Future Phase

When Notion integration is enabled, capture:

- source video title and `video_id`
- John's question
- grounded answer
- citation metadata
- local answer ID
- sync timestamp

Do not mark a Notion record as completed unless local answer generation and citation capture were verified.
