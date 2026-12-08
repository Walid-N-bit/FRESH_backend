# FRESH Backend

Backend for the FRESH experimental implementation. It provides experiment
management, client/path registration, application-data reception, measurement
persistence, and result export.

The backend **does not** run the FRESH heuristic and **does not** make
path-selection decisions. Each laptop runs an independent FRESH client that
performs probing, estimation, path selection, replication and application-data
transmission. The server receives the transmitted application data, measures
its reception, returns those measurements, and stores the evidence the client
uploads afterwards.

## Core design

The application-transmission path and the measurement-persistence path are
kept separate:

1. `POST /data` is the experimental transmission itself.
   - Authenticated with a client token.
   - Receives a raw application payload.
   - Measures the server-side reception timestamp, payload size and optional
     SHA-256 integrity.
   - Returns the measurements to the client.
   - **Never stores the payload** and does not persist a reception record.
2. `POST /measurements/batch` is the evidence-recording path.
   - The client combines its own observations (generation time, transmission
     time, decision values) with the server measurements returned by `/data`.
   - The combined record is uploaded and persisted in PostgreSQL.
   - Ingestion is idempotent through client-generated event IDs.

This means a successful `/data` response means "the server received and
processed the request"; it does not mean "the measurement has been persisted".

## Requirements

- Python 3.10+
- PostgreSQL 14+ (production and integration use)
- SQLite is used automatically by the test suite

## Quick start (local)

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements-dev.txt

cp .env.example .env
# edit .env: set SECRET_KEY and DATABASE_URL

alembic upgrade head
uvicorn app.main:app --reload
```

Open <http://localhost:8000/docs> for the interactive OpenAPI documentation.

## Quick start (Docker Compose)

```bash
export SECRET_KEY="$(openssl rand -hex 32)"
docker compose up --build
```

The API container runs `alembic upgrade head` before starting Uvicorn. The
database is exposed on host port `5555`; the API is exposed on port `8000`.

## Configuration

Configuration is read from environment variables, optionally from `.env`.
The names used by the previous version of the project are preserved.

| Variable | Default | Purpose |
|---|---|---|
| `ENV` | `development` | `production` requires an explicit `SECRET_KEY` |
| `LOG_LEVEL` | `INFO` | Python logging level |
| `SECRET_KEY` | ephemeral in development | JWT signing key |
| `JWT_ALGO` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXP_MIN` | `360` | User access-token lifetime |
| `CLIENT_TOKEN_BYTES` | `32` | Random bytes in a client token |
| `DATABASE_URL` | local PostgreSQL URL | SQLAlchemy database URL |
| `DB_ECHO` | `false` | SQLAlchemy SQL logging |
| `MAX_PAYLOAD_BYTES` | `10485760` | Maximum accepted `/data` payload |
| `CORS_ORIGINS` | `*` | Comma-separated allowed browser origins |

In production, always set `SECRET_KEY`; the application refuses to start
without it.

## Authentication

There are two independent principals:

### Users

Users register with a username and password (no email address is required).

- `POST /users/register`
- `POST /users/login` — OAuth2 password form, returns a JWT bearer token
- `GET/PATCH/DELETE /users/me`

The old `POST /token` route is kept as a hidden alias for backwards
compatibility.

### Clients

Each experimental laptop registers under an experiment:

```http
POST /clients/register
Content-Type: application/json

{
  "experiment_id": "…",
  "client_name": "laptop-1",
  "os_name": "Linux",
  "os_version": "6.8",
  "client_version": "0.1.0"
}
```

The response contains the client ID and an opaque `client_token`. The token is
returned **once**; only its SHA-256 hash is stored. Use it as a bearer token
for client-authenticated endpoints:

```http
Authorization: Bearer <client_token>
```

Client registration is intentionally unauthenticated so a laptop can join an
experiment without user credentials. In an untrusted network, restrict access
to `/clients/register` at the network layer or add an experiment registration
secret.

## API overview

Full details are available in `/docs`.

### Users and experiments

| Method | Route |
|---|---|
| `POST` | `/users/register` |
| `POST` | `/users/login` |
| `GET`, `PATCH`, `DELETE` | `/users/me` |
| `POST`, `GET` | `/experiments` |
| `GET`, `PATCH` | `/experiments/{experiment_id}` |
| `POST` | `/experiments/{experiment_id}/start` |
| `POST` | `/experiments/{experiment_id}/stop` |
| `POST` | `/experiments/{experiment_id}/abort` |
| `GET` | `/experiments/{experiment_id}/status` |

Experiment lifecycle: `created → running → stopped`, or `created/running →
aborted`. Starting and stopping are strict transitions; invalid transitions
return `409`.

### Clients and paths

| Method | Route | Principal |
|---|---|---|
| `POST` | `/clients/register` | none |
| `GET` | `/clients?experiment_id=…` | user |
| `GET`, `PATCH` | `/clients/{client_id}` | user |
| `GET` | `/clients/{client_id}/paths` | user |
| `POST` | `/paths` | client |
| `PATCH`, `DELETE` | `/paths/{path_id}` | client |

Paths are unique per client through `path_identifier`.

### Application data

`POST /data` accepts the raw payload as the request body. Metadata is passed
as query parameters; this keeps the transmission path free of multipart
framing and avoids spooling payloads to disk.

```http
POST /data?update_id=<uuid>&transmission_id=<uuid>&path_identifier=wifi&checksum_sha256=<hex>
Authorization: Bearer <client_token>
Content-Type: application/octet-stream

<raw application bytes>
```

Response:

```json
{
  "status": "received",
  "update_id": "…",
  "transmission_id": "…",
  "path_identifier": "wifi",
  "server_received_at": "2026-12-07T16:00:00.000000Z",
  "received_payload_size": 1024,
  "integrity_valid": true,
  "checksum_sha256": "…"
}
```

- `server_received_at` is captured before the payload is read.
- `integrity_valid` is `null` when no checksum is supplied.
- Payloads larger than `MAX_PAYLOAD_BYTES` return `413`.
- The payload is never written to disk or to the database.

### Measurement persistence

| Method | Route | Principal |
|---|---|---|
| `POST` | `/measurements/batch` | client |
| `POST` | `/measurements/probes/batch` | client |
| `GET` | `/measurements?experiment_id=…` | user |
| `GET` | `/measurements/probes?experiment_id=…` | user |
| `POST` | `/updates`, `/updates/batch` | client |
| `GET` | `/updates?experiment_id=…` | user |
| `POST` | `/decisions` | client |
| `GET` | `/decisions?experiment_id=…` | user |
| `POST` | `/transmissions`, `/transmissions/batch` | client |
| `GET` | `/transmissions?experiment_id=…` | user |
| `GET` | `/receptions?experiment_id=…` | user |

A combined measurement record contains the update, the FRESH decision, the
actual transmission and the server-observed reception:

```json
[
  {
    "update": {
      "id": "…",
      "update_sequence": 1,
      "generation_time": "2026-12-07T16:00:00Z",
      "payload_size": 1024,
      "deadline_ms": 500,
      "clock_offset_ms": -12.4,
      "clock_uncertainty_ms": 1.8
    },
    "decision": {
      "update_id": "…",
      "decision_time": "2026-12-07T16:00:00.010Z",
      "remaining_lifetime_ms": 490,
      "best_path_id": "…",
      "best_probability": 0.9,
      "selected_paths": ["…"],
      "path_probabilities": {"…": 0.9},
      "path_rtt_estimates": {"…": 12.5},
      "candidate_gains": {"…": 0.9},
      "history_sizes": {"…": 10},
      "decision": "SEND"
    },
    "transmission": {
      "id": "…",
      "event_id": "…",
      "update_id": "…",
      "path_id": "…",
      "transmission_time": "2026-12-07T16:00:00.020Z",
      "payload_size": 1024,
      "status": "sent"
    },
    "reception": {
      "event_id": "…",
      "update_id": "…",
      "path_identifier": "wifi",
      "reception_time": "2026-12-07T16:00:00.030Z",
      "payload_size": 1024,
      "integrity_valid": true
    }
  }
]
```

`decision` and `reception` are optional. If `reception.transmission_id` is
omitted it is filled from the transmission in the same record. The update,
transmission and reception IDs must agree; mismatches return `422`.
Transmissions and receptions must reference a path registered for the
authenticated client; an unknown path returns `404`.

Ingestion is atomic and idempotent. Retrying the same upload reports
`duplicates_skipped` and does not create duplicate records. Event IDs are
unique per client; reusing an event ID for another client or update is
rejected.

Probe observations are uploaded separately and failed probes are retained:

```json
[
  {
    "event_id": "…",
    "path_identifier": "wifi",
    "probe_sequence": 0,
    "sent_at": "2026-12-07T16:00:00Z",
    "received_at": "2026-12-07T16:00:00.012Z",
    "rtt_ms": 12.0,
    "success": true,
    "timeout": false
  },
  {
    "event_id": "…",
    "path_identifier": "wifi",
    "probe_sequence": 1,
    "sent_at": "2026-12-07T16:00:00.100Z",
    "rtt_ms": null,
    "success": false,
    "timeout": true
  }
]
```

### Results

| Method | Route |
|---|---|
| `GET` | `/experiments/{experiment_id}/results` |
| `GET` | `/experiments/{experiment_id}/events` |
| `GET` | `/experiments/{experiment_id}/export` |

`results` returns raw counts and transmitted/received byte totals. Evaluation
metrics such as timely-delivery ratio, useful delivered volume and replication
overhead are intentionally left to offline analysis.

`export` returns the complete raw evidence set as JSON: experiment, clients,
paths, updates, decisions, transmissions, receptions and probe observations.

## Data model

- **users** — username, password hash, active flag.
- **experiments** — owner, lifecycle status, JSONB configuration, algorithm
  version, start/end timestamps.
- **clients** — experiment, name, token hash, OS/client version, registration
  time.
- **paths** — client, client-side path identifier, interface, technology,
  source address.
- **probe_observations** — every probe, including failures and timeouts.
- **updates** — client-generated update ID, sequence, generation time, payload
  size, deadline, and optional clock-offset/uncertainty estimates for one-way
  delay analysis.
- **decisions** — decision time, remaining lifetime, best path/probability,
  selected paths, per-path probabilities/RTT estimates, candidate gains,
  history sizes, outcome.
- **transmissions** — one row per actual copy sent; unique event ID.
- **receptions** — one row per server-observed arrival; unique event ID,
  server reception time, payload size, integrity result, backend ingestion
  time. Multiple receptions of the same update are kept separate.

Application payloads received through `/data` are transient and are not part
of this schema.

## Experimental correctness notes

- All timestamps are stored as timezone-aware UTC values. Backend ingestion
  time is kept distinct from client and server event times.
- The server reports its reception time; it does not infer client-side
  measurements.
- `RTT` is not one-way delay. Clients may optionally include
  `clock_offset_ms` and `clock_uncertainty_ms` with each update so one-way
  delay can be computed offline; if RTT is used as a proxy, that approximation
  must be documented in the client and evaluated offline.
- Late measurement uploads are accepted after an experiment stops, because
  the records may have been generated while it was running.
- Replicated transmissions and duplicate receptions are never merged.

## Testing

```bash
pip install -r requirements-dev.txt
pytest
```

By default the suite uses an in-memory SQLite database and FastAPI's
`TestClient`. To run the same tests against PostgreSQL, set
`TEST_DATABASE_URL` to a disposable database URL:

```bash
TEST_DATABASE_URL=postgresql+psycopg://postgres:mypass@localhost:5555/fresh_test pytest
```

The suite covers registration, authentication, experiment lifecycle, path
management, `/data` reception and size limits, probe persistence, idempotent
measurement batches, correlation validation, late uploads, atomic batch
failure, authorization, results and export.

## Project layout

```text
app/
  main.py                 FastAPI application
  config.py               pydantic-settings configuration
  api/
    router.py             aggregate router
    endpoints/            users, experiments, clients, paths, data,
                          measurements, updates, decisions, transmissions,
                          receptions, results
  models/                 SQLAlchemy models
  schemas/                Pydantic request/response schemas
  services/               business logic and persistence
  database/               base, engine and session
  dependencies/           authentication and ownership
  utils/                  timestamps, validation, security
alembic/                  database migrations
tests/                    pytest suite
```

## Migration notes from the previous version

This backend replaces the earlier file-upload/transmission-metrics service.
Kept and adapted:

- FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, PostgreSQL and Docker.
- JWT user authentication, Argon2 password hashing and the existing
  environment-variable names.
- The root health endpoint and the `/token` login alias.

Removed because they do not belong to the experiment platform described in
the implementation plan:

- File upload/download endpoints and the `file_metadata` table.
- The ad-hoc `transmission_metrics` table and CSV/metrics file storage.
- The raw-socket reference client in `app/client.py` (clients are independent
  programs, not part of the backend).
- Ad-hoc test scripts in `tests/`, replaced by a real pytest suite.

The database schema is a new initial migration. Existing databases from the
old project must be recreated or migrated separately.
