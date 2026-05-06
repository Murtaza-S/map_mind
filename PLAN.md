# MapMind — Project Plan

## What Is This?

Paste an Instagram reel or post URL. MapMind downloads the video/post metadata, extracts the caption/description, and runs it through an AI model to produce a structured recommendation card — covering restaurants, dishes, and travel spots. Cards are stored in PostgreSQL and shown in a dashboard UI with filters and Google Maps integration.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend API | Python + FastAPI |
| Content download | yt-dlp |
| AI analysis | Configurable via `.env` (default: Claude API) |
| Database | PostgreSQL + SQLAlchemy (async) |
| Migrations | Alembic |
| Maps | Google Maps Places API |
| Frontend | React + Vite |
| Job queue | Celery + Redis |
| Config | Pydantic Settings (.env file) |

---

## Project Structure

```
map_mind/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI app entry
│   │   ├── config.py                # Pydantic settings (AI provider, API keys)
│   │   ├── db.py                    # Async SQLAlchemy session
│   │   ├── models/
│   │   │   └── item.py              # SQLAlchemy Item model
│   │   ├── schemas/
│   │   │   └── item.py              # Pydantic request/response schemas
│   │   ├── routers/
│   │   │   ├── ingest.py            # POST /ingest — accepts Instagram URL
│   │   │   └── items.py             # GET /items, GET /items/{id}
│   │   ├── controllers/
│   │   │   ├── ingest.py            # Pre-processing logic, decides which services to call
│   │   │   └── items.py             # Query filtering logic before hitting services
│   │   ├── services/
│   │   │   ├── downloader.py        # yt-dlp wrapper — fetches URL metadata + caption
│   │   │   ├── ai/
│   │   │   │   ├── base.py          # Abstract AIProvider interface
│   │   │   │   ├── claude.py        # Claude implementation
│   │   │   │   ├── openai_provider.py
│   │   │   │   └── gemini.py
│   │   │   ├── maps.py              # Google Maps Places API search
│   │   │   └── pipeline.py          # Orchestrates full processing flow
│   │   └── tasks/
│   │       └── process.py           # Celery task wrapping pipeline
│   ├── alembic/                     # DB migrations
│   ├── .env.example                 # Template for secrets
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── components/
│   │   │   ├── Sidebar.tsx          # Category / city filters
│   │   │   ├── CardGrid.tsx         # Item cards grid
│   │   │   └── ItemCard.tsx         # Single card with map link
│   │   └── api.ts                   # Fetch wrappers for backend
│   └── package.json
└── docker-compose.yml               # PostgreSQL + Redis
```

---

## Layer Responsibilities

| Layer | Responsibility |
|---|---|
| **Router** | HTTP only — parse request, call controller, return response |
| **Controller** | Pre-processing, validation logic, decides which services to call and in what order |
| **Service** | Single-concern — download, AI analysis, maps lookup, etc. |
| **Pipeline** | Composes services in sequence inside the Celery task |

Example flow for `POST /ingest`:
```
router/ingest.py
    └── controller/ingest.py   ← validates URL format, normalises Instagram URL,
    │                             decides if caption-only or full download needed
    └── pipeline.py            ← calls downloader → AI → maps → DB save
```

---

## Database Model

```python
class Item(Base):
    id: UUID
    url: str                  # original Instagram URL
    status: str               # pending | processing | done | failed
    name: str
    category: str             # food | place
    location_city: str
    location_country: str
    description: str
    tags: list[str]           # JSONB array — generated from caption by AI
    ai_provider: str          # which AI was used
    maps_url: str
    maps_place_id: str
    maps_rating: float
    latitude: float
    longitude: float
    thumbnail_path: str
    created_at: datetime
```

---

## Processing Pipeline

```
User pastes URL
      │
      ▼
POST /ingest
    └── controller/ingest.py  (URL normalisation, pre-processing)
      │
      ▼
enqueue Celery task  →  return job_id immediately
        │
        ▼
[Celery Worker — pipeline.py]
1. downloader.py   → yt-dlp fetches caption, thumbnail, basic metadata
2. AI provider     → caption + metadata → name, category, location, tags, description
3. Google Places   → lat/lng, rating, maps URL
4. PostgreSQL      → save Item record, status = done
        │
        ▼
Frontend polls GET /items/{job_id} → card appears in dashboard
```

> Audio transcription and frame extraction are **not in scope** for now.
> The pipeline is structured so they can be inserted as additional steps in `pipeline.py` later.

---

## AI Provider — Configurable

Set `AI_PROVIDER=claude` (or `openai`, `gemini`) in `.env`.

All providers implement the same interface:

```python
class AIProvider(ABC):
    def analyze(
        self,
        caption: str,
        metadata: dict,         # title, author, hashtags from yt-dlp
    ) -> AnalysisResult:
        ...

@dataclass
class AnalysisResult:
    name: str
    category: str           # food | place
    location_city: str
    location_country: str
    description: str
    tags: list[str]         # extracted from caption text
```

---

## Frontend Dashboard Layout

```
+------------------+-------------------------------------------+
|  Filters         |  [Search bar]                             |
|                  |                                           |
|  Category        |  +----------+  +----------+  +--------+  |
|  [ ] Food        |  | Card     |  | Card     |  | Card   |  |
|  [ ] Place       |  | Name     |  | Name     |  | ...    |  |
|                  |  | Tokyo    |  | Osaka    |  |        |  |
|  City            |  | ⭐ 4.2   |  | ⭐ 4.5   |  |        |  |
|  [ ] Tokyo       |  | [Maps]   |  | [Maps]   |  |        |  |
|  [ ] Osaka       |  +----------+  +----------+  +--------+  |
|  [ ] London      |                                           |
+------------------+-------------------------------------------+
```

---

## Requirements Checklist

### Functional
- [ ] Accept Instagram reel/post URL via API
- [ ] Download caption, thumbnail, and metadata using yt-dlp
- [ ] Analyze caption + metadata with configurable AI provider (Claude default)
- [ ] Extract: name, category, location, description, tags from caption
- [ ] Search Google Maps Places API for extracted location
- [ ] Store structured result in PostgreSQL
- [ ] Dashboard UI with filter by category and city
- [ ] Card view with thumbnail, summary, Google Maps link
- [ ] Status indicator while a card is being processed

### Expandable later (not in scope now)
- [ ] Audio transcription via Whisper
- [ ] Video frame extraction and visual analysis
- [ ] Multi-user auth

### Non-functional
- [ ] AI provider swappable via `.env` — no code change needed
- [ ] Processing is async and non-blocking
- [ ] Auth-ready architecture (no auth now, pluggable later)
- [ ] All secrets in `.env`, never hardcoded

---

## Build Phases

### Phase 1 — Backend skeleton
FastAPI app, Pydantic config, SQLAlchemy models, Alembic migration, docker-compose (Postgres + Redis), `requirements.txt`

### Phase 2 — Ingestion pipeline
yt-dlp downloader service, controller pre-processing logic, Celery task wiring it together

### Phase 3 — AI analysis layer
Abstract `AIProvider` base class, Claude implementation first, OpenAI and Gemini stubs, config-driven instantiation in `pipeline.py`

### Phase 4 — Google Maps
Places API text search by place name, enrich `Item` with coordinates, rating, and Maps URL

### Phase 5 — Frontend
React + Vite dashboard, Sidebar with filters, CardGrid, ItemCard component, status polling via `GET /items/{id}`

### Phase 6 — Polish
Retry logic on failures, thumbnail storage (local filesystem), error states in UI

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/ingest` | Submit Instagram URL, returns `job_id` |
| `GET` | `/items` | List all items (supports `?category=&city=` filters) |
| `GET` | `/items/{id}` | Get single item with full details |

---

## Environment Variables (`.env`)

```
# AI
AI_PROVIDER=claude          # claude | openai | gemini
ANTHROPIC_API_KEY=
OPENAI_API_KEY=
GOOGLE_AI_API_KEY=

# Maps
GOOGLE_MAPS_API_KEY=

# Database
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/mapmind

# Redis / Celery
REDIS_URL=redis://localhost:6379/0

# Storage
MEDIA_DIR=./media           # local path for thumbnails
```

---

## Verification

1. `docker-compose up` → Postgres and Redis running
2. `uvicorn app.main:app --reload` + `celery -A app.tasks worker`
3. `POST /ingest {"url": "<instagram reel url>"}` → returns `{"job_id": "..."}`
4. Poll `GET /items/{job_id}` → `status` transitions `pending → processing → done`
5. `GET /items` → structured card data with maps URL populated
6. Open frontend → card appears in dashboard, filters work, map link opens Google Maps
