# Line-by-Line Guide For Main Files

This is not every single file line in the project.
It focuses on the files interviewers are most likely to ask about.

## `app/main.py`

- `from contextlib import asynccontextmanager`
  Used to manage startup and shutdown lifecycle cleanly.

- `configure_logging()`
  Starts structured logging before requests begin.

- `@asynccontextmanager`
  Creates the FastAPI lifespan hook.

- `if settings.scheduler_enabled: scheduler_manager.start()`
  Starts retry scheduling only when enabled in config.

- `yield`
  Hands control back to FastAPI while the app is running.

- `FastAPI(...)`
  Builds the app object with name, version, debug mode, and lifespan.

- `app.add_middleware(CORSMiddleware, ...)`
  Allows frontend or Swagger clients to call the API.

- `app.add_middleware(SimpleRateLimitMiddleware)`
  Prevents one client from flooding the service.

- `app.add_middleware(RequestContextMiddleware)`
  Adds request ID tracking and request timing logs.

- `register_exception_handlers(app)`
  Makes error responses consistent.

- `app.include_router(api_router, prefix=settings.api_v1_prefix)`
  Mounts all versioned API routes under `/api/v1`.

## `app/db/session.py`

- `create_async_engine(...)`
  Creates the async SQLAlchemy engine.

- `pool_pre_ping=True`
  Checks connections before use so stale connections are less likely to break requests.

- `async_sessionmaker(...)`
  Creates reusable async DB sessions.

- `@event.listens_for(engine.sync_engine, "connect")`
  Runs setup code every time SQLite opens a connection.

- `PRAGMA foreign_keys=ON`
  Makes SQLite enforce foreign key relationships.

- `PRAGMA journal_mode=WAL`
  Improves read and write concurrency in SQLite.

- `PRAGMA synchronous=NORMAL`
  Balances durability and speed.

- `PRAGMA busy_timeout=5000`
  Makes SQLite wait briefly instead of failing immediately when the DB is busy.

- `get_db_session()`
  Yields one DB session per request.

## `app/services/call_service.py`

- `self.call_log_repository = CallLogRepository(session)`
  Creates the DB access helper for call logs.

- `self.vapi_client = VapiClient()`
  Creates the integration client for outbound calls.

- `trigger_calls(...)`
  Main workflow to start outbound calls.

- `list_active_for_calling(...)`
  Loads only caregivers who should be called.

- `call_log = CallLog(...)`
  Creates an internal record before calling Vapi.

- `await self.vapi_client.create_outbound_call(...)`
  Sends the outbound request to Vapi.

- `call_log.vapi_call_id = response.get("id")`
  Stores the external provider call ID for later webhook matching.

- `except AppException:`
  If Vapi fails, mark failure and push retry work instead of crashing the whole batch.

- `process_webhook(...)`
  Handles asynchronous call updates from Vapi.

- `call_log = await self.call_log_repository.get_by_vapi_call_id(vapi_call_id)`
  Finds the internal row using the provider call ID.

- `call_log.transcript = message.get("transcript") or call_log.transcript`
  Updates transcript safely without wiping an older value with `None`.

- `should_analyze = payload_type in {"call.ended", "call.completed"}`
  Waits until the call is finished before transcript analysis.

- `await self._queue_retry(...)`
  Schedules retries only for retryable outcomes.

- `retry_due_calls(...)`
  Background workflow for processing queued retries.

## `app/repositories/caregiver.py`

- `select(Caregiver).order_by(Caregiver.caregiver_id.asc()).limit(limit)`
  Uses ordered limited reads for predictable paging.

- `if after_id is not None`
  Enables keyset pagination, which is better for large datasets than deep offsets.

- `select(func.count()).select_from(Caregiver)`
  Gets total count for UI display.

## `app/core/exceptions.py`

- `AppException`
  Custom business exception for clean service-layer errors.

- `@app.exception_handler(RequestValidationError)`
  Converts input validation problems into readable API responses.

- `@app.exception_handler(AppException)`
  Converts known application errors into consistent JSON.

- `@app.exception_handler(Exception)`
  Final fallback so unexpected crashes do not leak stack traces to users.

## `app/integrations/openai_client.py`

- `self.enabled = bool(settings.openai_api_key)`
  Turns OpenAI integration on only when a key exists.

- `self.client.responses.create(...)`
  Sends transcript text to OpenAI for classification.

- `json.loads(text_output)`
  Parses the model response into structured data.

- `_fallback_extract(...)`
  Gives a deterministic backup path if OpenAI is unavailable or parsing fails.
