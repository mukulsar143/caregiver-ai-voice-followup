# System Design

## High-level architecture

```text
Admin/API Client
      |
      v
 FastAPI API Layer
      |
      v
 Service Layer -----------------> APScheduler Retry Worker
      |                                  |
      v                                  v
 Repository Layer -----------------> SQLite
      |
      +---------------------------> Vapi API
      |
      +---------------------------> OpenAI API
```

## Why this design works

- FastAPI gives an async-first API surface, strong typing, and fast development speed.
- SQLAlchemy plus Alembic is the most interview-friendly Python ORM stack for maintainable schema evolution.
- Vapi is isolated behind an integration client, so provider changes do not leak into the service layer.
- APScheduler is enough for an MVP where retries are important but the organization does not want Celery complexity yet.
- The repository plus service pattern keeps controllers thin and business rules testable.

## Component responsibilities

### API layer

Receives HTTP requests, validates payloads, injects DB sessions, and returns typed responses.

### Service layer

Contains business workflows:

- create caregiver
- trigger outbound calls
- process webhooks
- schedule retries
- compute dashboard metrics

### Repository layer

Contains database access patterns and shared query logic.

### Integration layer

Wraps Vapi and OpenAI. This keeps vendor-specific payload shape, auth, and error handling out of the core application.

### Scheduler

Polls `retry_queue` for due retries and reuses the same `CallService` flow. Reusing service logic avoids a second code path for retries.

## Request flow details

### Outbound call flow

```text
POST /calls/trigger
  -> CallService.trigger_calls()
    -> query eligible caregivers
    -> create call_logs row
    -> call Vapi outbound API
    -> save vapi_call_id
    -> commit
```

### Webhook flow

```text
Vapi webhook
  -> POST /webhooks/vapi
    -> validate shared secret
    -> find call_log by vapi_call_id
    -> update status/transcript/recording
    -> analyze transcript with OpenAI if call ended
    -> queue retry if failed/missed/voicemail
    -> commit
```

### Retry flow

```text
APScheduler tick
  -> load due retry_queue rows
  -> mark processing
  -> re-initiate outbound call
  -> mark completed or re-schedule
  -> dead-letter when retry limit reached
```

## Sequence diagrams

### Initial outbound call

```text
Admin -> FastAPI: POST /calls/trigger
FastAPI -> CallService: trigger_calls()
CallService -> CaregiverRepository: list_active_for_calling()
CallService -> CallLogRepository: create(call_log)
CallService -> VapiClient: create_outbound_call()
VapiClient -> Vapi API: POST /call
Vapi API -> VapiClient: call created
VapiClient -> CallService: vapi_call_id
CallService -> DB: commit
CallService -> FastAPI: queued call ids
FastAPI -> Admin: 202 Accepted
```

### Webhook completion

```text
Vapi -> FastAPI: POST /webhooks/vapi
FastAPI -> CallService: process_webhook()
CallService -> CallLogRepository: get_by_vapi_call_id()
CallService -> OpenAIAnalysisClient: extract_response()
OpenAIAnalysisClient -> OpenAI API: classify transcript
OpenAI API -> OpenAIAnalysisClient: classification + summary
CallService -> RetryQueueRepository: create() if retry needed
CallService -> DB: commit
FastAPI -> Vapi: 202 Accepted
```

## Scalability path

### Current MVP scaling

- One API service can handle CRUD, outbound call triggering, and webhooks.
- SQLite handles local development and assignment-scale state well.
- APScheduler is acceptable when only one scheduler instance is active.

### Next scale step

- Move retries to Celery or a cloud queue.
- Run multiple API instances behind a load balancer.
- Keep a single dedicated worker deployment for retries.
- Precompute analytics into `analytics_daily` nightly.
- Add Redis for rate limiting, idempotency, and short-lived state.

### Microservice migration path

When scale grows, split on bounded contexts:

1. `caregiver-service`
2. `calling-orchestrator`
3. `webhook-processor`
4. `analytics-service`

This design makes that easy because external providers, services, and repositories are already separated.

## Why each technology is chosen

- `FastAPI`: fast delivery, async support, clean typing, OpenAPI docs.
- `SQLite`: fastest path to run locally with zero external DB setup.
- `SQLAlchemy`: flexible ORM with strong ecosystem.
- `Alembic`: production-safe schema versioning.
- `Vapi`: managed AI voice call orchestration.
- `OpenAI`: optional transcript classification without building NLP rules.
- `Docker`: consistent local and deployment runtime.
- `APScheduler`: pragmatic retry automation before introducing a broker.

## Failure handling strategy

- Provider call creation failures mark the call as failed and enqueue retry work.
- Webhook processing is idempotent by using `vapi_call_id` lookup.
- Missing OpenAI credentials do not break the call flow.
- Global exception handling prevents stack traces from leaking to clients.
- Structured logs keep incidents searchable.

## Honest scale note

SQLite was chosen because you requested simpler setup.

That is a good choice for:

- assignment delivery
- demos
- easy onboarding

For real heavy production scale with millions of users, keep the same app structure but move the database to PostgreSQL or MySQL.
