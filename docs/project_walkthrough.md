# Project Walkthrough

## Simple mental model

Read this project like this:

`API -> service -> repository -> database`

And for outside systems:

`service -> integration -> Vapi/OpenAI`

## Folder explanation

### `app/api`

This is the entry point for browser or client requests.

It should:

- receive data
- validate data
- call service methods
- return responses

It should not:

- write raw SQL
- contain long business logic

### `app/core`

Shared infrastructure.

- `config.py`: loads environment variables
- `exceptions.py`: central error responses
- `logging.py`: structured JSON logging
- `rate_limit.py`: protects the API from overload

### `app/db`

Database setup.

- `base.py`: shared SQLAlchemy base class
- `session.py`: database engine and sessions

### `app/models`

Database tables.

- `caregiver.py`: caregiver master records
- `call_log.py`: each call attempt
- `retry_queue.py`: retry jobs
- `scheduler_job.py`: scheduler metadata
- `analytics_daily.py`: aggregated analytics

### `app/repositories`

Database query layer.

Why it exists:

- keeps services cleaner
- makes query optimization easier
- avoids repeating query code

### `app/services`

Business logic layer.

Most important file:

- `call_service.py`

That file does:

1. choose caregivers to call
2. create internal call logs
3. send outbound request to Vapi
4. process Vapi webhooks
5. analyze transcript
6. create retry jobs

### `app/integrations`

Outside systems.

- `vapi_client.py`: sends outbound requests to Vapi
- `openai_client.py`: extracts classification and summary from transcript

### `app/schemas`

Pydantic request and response models.

These make:

- input safer
- output cleaner
- API docs better

### `app/scheduler`

Background retry processing.

It checks due retry jobs and re-runs failed calls.

## Important file explanation

### `app/main.py`

This is the bootstrap file.

It:

- creates the FastAPI app
- starts scheduler on startup
- adds middleware
- registers exception handling
- mounts the routes

### `app/db/session.py`

Important ideas:

- `create_async_engine(...)`
  creates the database connection engine

- `async_sessionmaker(...)`
  creates request-safe DB sessions

- SQLite `PRAGMA` settings
  improve concurrency and reliability for SQLite

### `app/core/exceptions.py`

Important truth:

Good backend code does not need `try/except` inside every single function.

Instead:

- validation errors are handled centrally
- business errors use `AppException`
- unexpected errors are caught globally

That is cleaner than wrapping every line in local exception blocks.

### `app/repositories/caregiver.py`

This file now supports keyset pagination through `after_id`.

Why that matters:

Offset pagination becomes slower on very large tables.
Keyset pagination is better when data grows.

## Does this follow performance rules?

Yes in a practical MVP sense:

- indexed tables
- async I/O
- limited batch size
- database-side aggregations
- retry queue isolation
- keyset pagination support
- fallback AI analysis path

## Does this follow optimistic or pessimistic concurrency?

This project mainly follows optimistic application flow:

- we assume most requests succeed
- we record state changes carefully
- we retry transient failures

It does not yet use row-version locking columns.
That is okay for this assignment and current workflow.

If later you need stricter concurrency control, add:

- version columns
- `SELECT ... FOR UPDATE` patterns in a stronger database
- distributed job locking for workers

## Can SQLite handle millions of users?

Important honest answer:

Not as the final production database for heavy concurrent traffic.

SQLite is good for:

- local development
- assignments
- demos
- small deployments

For millions of users, the code architecture is ready, but the database should become PostgreSQL or MySQL.

## What already helps at larger scale

- separation of concerns
- repositories for query tuning
- indexes on common filter columns
- keyset pagination
- analytics table for pre-aggregation path
- scheduler isolated from API routes

## What to upgrade for real million-user scale

1. Move DB from SQLite to PostgreSQL or MySQL
2. Move retries from APScheduler to Celery or a queue system
3. Precompute dashboard metrics
4. Partition `call_logs`
5. Add Redis for rate limiting and idempotency
6. Add worker deployments separate from API deployments
