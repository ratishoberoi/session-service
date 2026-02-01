# Session Service — Backend Engineer Take‑Home Assignment

## Overview

This project implements a production‑style backend **Session Service** using **FastAPI + PostgreSQL + Docker**. The service manages AI‑assisted instructional sessions, tracks user progress across manuals with variable step counts, stores full conversation transcripts, computes next steps, measures session duration, and sends asynchronous feedback updates to an external instruction delivery service.

The design emphasizes correctness, concurrency safety, idempotency, and clean layered architecture.

---

## Tech Stack

* Python 3.11
* FastAPI
* PostgreSQL
* SQLAlchemy ORM
* Alembic migrations
* Docker & docker‑compose
* httpx (async HTTP client)

---

## How To Run (Docker — One Command)

```bash
docker compose up --build
```

Service will start at:

```
http://localhost:8000
```

Swagger API docs:

```
http://localhost:8000/docs
```

---

## Architecture Overview

The service follows a layered backend architecture:

```
API Routes → Service Layer → Repository Layer → Database
                      ↓
               Feedback Client (async)
```
## Architecture Diagram

```mermaid
flowchart TB

UP[Instruction Platform / AI System]

UP -->|Progress / Messages / Session Calls| API[FastAPI Session Service]

subgraph API_LAYER[API Route Layer]
SR[Session Routes]
PR[Progress Routes]
MR[Message Routes]
QR[Session Query Routes]
end

API --> SR
API --> PR
API --> MR
API --> QR

subgraph SERVICE_LAYER[Service Layer — Business Logic]
SS[session_service]
PS[progress_service]
MS[message_service]
QS[session_query_service]
end

SR --> SS
PR --> PS
MR --> MS
QR --> QS

subgraph REPO_LAYER[Repository Layer — DB Only]
SREP[session_repo]
MREP[manual_repo]
TREP[transcript_repo]
PREP[progress_repo]
end

SS --> SREP
SS --> MREP
PS --> SREP
PS --> MREP
PS --> PREP
MS --> TREP
QS --> SREP
QS --> MREP

ORM[SQLAlchemy ORM]
DB[(PostgreSQL)]

SREP --> ORM
MREP --> ORM
TREP --> ORM
PREP --> ORM
ORM --> DB

PS -->|Background Task| FB[Async Feedback Client]
FB -->|HTTP Callback| EXT[External Instruction Service]
```

Layers:

* **API Layer** — request/response handling
* **Service Layer** — business rules & validation
* **Repository Layer** — DB operations only
* **Models** — SQLAlchemy schema
* **Migrations** — Alembic versioned schema
* **Utils** — external integrations

All business logic is kept out of route handlers.

---

## Database Schema Design

### Manuals

Stores instructional manuals with variable step counts.

Fields:

* manual_id (PK)
* title
* total_steps
* extra_data (JSON metadata)
* created_at

Rationale: Supports manuals with 2–100+ steps without hardcoding.

---

### Sessions

Tracks user learning sessions.

Fields:

* session_id (PK)
* user_id (indexed)
* manual_id (FK)
* current_step
* status (ACTIVE / CLOSED)
* started_at
* ended_at
* version (optimistic locking support)

Rationale: Supports lifecycle control and duration tracking.

---

### Transcript Messages

Stores ordered chat history.

Fields:

* id (PK)
* session_id (FK + index)
* sender
* message
* sequence_number
* created_at

Rationale: Sequence numbers guarantee ordering independent of timestamps.

---

### Progress Events (Idempotency Table)

Prevents duplicate progress updates.

Fields:

* id
* session_id (indexed)
* step_number
* status
* created_at

Rationale: Ensures duplicate upstream updates are processed only once.

---
## Progress Update Engine Flow

```mermaid
flowchart TD

REQ[POST /progress] --> ROUTE[Progress Route]
ROUTE --> SERVICE[progress_service]

SERVICE --> LOCK[SELECT session FOR UPDATE]

LOCK --> VALIDATE{Validate}
VALIDATE -->|invalid| ERR[Reject]
VALIDATE -->|valid| IDEMP{idempotency check}

IDEMP -->|duplicate| RETURN[Return unchanged]
IDEMP -->|new| RECORD[Insert progress_event]

RECORD --> RULE{DONE and next step?}
RULE -->|yes| INC[Increment step]
RULE -->|no| SKIP[No increment]

INC --> COMMIT[Commit TX]
SKIP --> COMMIT

COMMIT --> BG[Trigger Background Feedback Task]
COMMIT --> RESP[Return Session State]
```

## API Design

Endpoints are grouped by responsibility.

### Sessions

* POST /sessions — create session
* GET /sessions/{id} — retrieve session
* DELETE /sessions/{id} — delete session
* POST /sessions/{id}/close — close session
* GET /sessions/{id}/next-step — compute next recommended step

---

### Manuals

* POST /manuals — create manual
* GET /manuals/{id} — get manual

---

### Progress Updates

* POST /progress — accept DONE / ONGOING updates

Behavior:

* DONE increments step only if next sequential step
* ONGOING does not increment

---

### Conversation Messages

* POST /messages — add transcript message
* GET /messages/{session_id} — fetch ordered transcript

---

## Progress Engine Logic

Progress updates are processed with strict rules:

* Session row locked using `SELECT … FOR UPDATE`
* Step must not exceed manual.total_steps
* DONE increments only if step == current_step + 1
* ONGOING never increments
* Duplicate updates ignored via progress_events table
* Closed sessions reject updates

This ensures correctness under concurrency.

---
## Transcript Storage Flow

```mermaid
flowchart LR

MSG[POST /messages] --> ROUTE[Message Route]
ROUTE --> SERVICE[message_service]
SERVICE --> QUERY[Find max sequence_number]
QUERY --> NEXT[seq = max + 1]
NEXT --> INSERT[Insert message with seq]
INSERT --> DB[(transcripts table)]
```

## Concurrency Safety

Concurrent updates are handled using:

```
SELECT … FOR UPDATE
```

This row‑level lock prevents race conditions when multiple progress updates arrive simultaneously.

---

## Duplicate Protection (Idempotency)

Each progress update is recorded in `progress_events`.

Before processing an update, the service checks if an identical (session, step, status) event already exists. If yes, it is ignored.

This prevents double increments from repeated upstream calls.

---

## Out‑of‑Order Update Handling

If step 3 arrives before step 2:

* Update is accepted as event record
* Step counter is NOT incremented
* System waits for correct sequential DONE

---
## Data Model Relationships

```mermaid
erDiagram

MANUAL ||--o{ SESSION : has
SESSION ||--o{ TRANSCRIPT_MESSAGE : stores
SESSION ||--o{ PROGRESS_EVENT : records

MANUAL {
  string manual_id PK
  string title
  int total_steps
}

SESSION {
  string session_id PK
  string user_id
  int current_step
  string status
  datetime started_at
  datetime ended_at
}

TRANSCRIPT_MESSAGE {
  int id PK
  string session_id FK
  int sequence_number
  string sender
}

PROGRESS_EVENT {
  int id PK
  string session_id FK
  int step_number
  string status
}
```

## Session Duration Tracking

* started_at set automatically on create
* ended_at set on close endpoint
* Duration = ended_at − started_at
* Updates after close are rejected

Supports sessions from seconds to 30+ minutes.

---

## Feedback Mechanism (External Integration)

After each valid progress update, the service triggers an **asynchronous background callback** to an external instruction delivery service.

Implementation:

* FastAPI BackgroundTasks
* httpx AsyncClient
* timeout protected
* failure does not affect API response

This ensures non‑blocking behavior.

---

## Error Handling Strategy

The API returns structured HTTP errors for:

* invalid steps
* missing manuals
* session not found
* closed sessions
* user mismatch

No silent failures.

---

## Assumptions

* Upstream authentication already handled
* Message text already validated upstream
* External feedback service may fail — handled gracefully
* Manual step content stored externally (only metadata stored here)

---

## API Demo

Use Swagger UI:

```
http://localhost:8000/docs
```

Suggested demo flow:

1. Create manual
2. Create session
3. Send progress DONE step 1
4. Send ONGOING step 2
5. Add messages
6. Fetch transcript
7. Get next step
8. Close session

---

## Why This Design

This solution prioritizes:

* correctness over shortcuts
* concurrency safety
* idempotency
* clean separation of layers
* migration‑based schema management
* async integration patterns

It is designed to resemble production backend service patterns rather than minimal CRUD.

---

## End

This completes the Session Service implementation.
