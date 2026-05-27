# Interview Preparation

## Likely questions with strong answers

### 1. Why did you choose a layered architecture instead of putting logic directly in FastAPI routes?

Routes should stay thin because HTTP transport concerns and business rules change for different reasons. By moving orchestration into services and data access into repositories, I made the system easier to test, easier to refactor, and easier to scale into separate workers later without duplicating logic.

### 2. Why MySQL for this use case?

This system is transactional and relational. We have caregivers, calls, retries, and analytics that need consistent joins, clear indexing, and safe updates. MySQL is a strong default in startup environments because it is reliable, widely understood, and easy to operate.

### 3. Why create a `call_logs` row before calling Vapi?

I want an internal audit record even if the provider request fails. That gives us full traceability, lets us mark provider failures explicitly, and makes retry orchestration easier because we always have an internal call identifier first.

### 4. Why is retry logic in a separate table instead of only updating `call_logs`?

Retries are operational workflow, not just historical outcome. Separating them keeps `call_logs` as the audit trail and `retry_queue` as the work queue. That also makes it easier to migrate retries to Celery or SQS later.

### 5. How does the webhook lifecycle work?

Vapi starts the call and later sends lifecycle events such as progress, completion, and possibly transcript availability. The webhook endpoint validates the secret, finds the internal `call_log` by `vapi_call_id`, updates the call metadata, optionally analyzes the transcript with OpenAI, and schedules a retry if the outcome is missed, voicemail, or failed.

### 6. Why use OpenAI here?

The transcript may contain natural language rather than a strict button press. OpenAI helps normalize responses into business-friendly classifications like completed, already submitted, or will complete later. I kept it optional so the core call system still works if the AI analysis service is unavailable.

### 7. What are the biggest scaling concerns in this MVP?

- APScheduler should run in only one worker instance or it can double-process retries.
- Dashboard aggregation from raw call logs may get expensive at larger volume.
- Webhook throughput can spike if call batches are large.
- Provider rate limits need to be respected during batch calling.

The next step would be a distributed queue and dedicated worker processes.

### 8. How would you make this horizontally scalable?

I would separate API instances from worker instances, move retry processing to Celery or a queue service, add Redis for idempotency and rate limiting, and ensure the webhook processor is idempotent. At that point we can scale API and worker counts independently.

### 9. Why async FastAPI instead of synchronous Flask or Django?

This system is integration-heavy. We spend time waiting on MySQL, Vapi, and optionally OpenAI. Async helps keep request handlers efficient under I/O load without increasing thread overhead. It is especially useful for webhook handling and outbound provider calls.

### 10. What indexes matter most here?

- `caregivers(phone_number)` for uniqueness and support lookups.
- `caregivers(status, last_call_date)` to fetch eligible call targets.
- `call_logs(caregiver_id, created_at)` for history views.
- `call_logs(call_status, created_at)` for dashboards.
- `retry_queue(status, scheduled_at)` for efficient retry polling.

### 11. Why not start with Celery immediately?

Celery is powerful, but it adds a broker, a worker deployment model, and more operational complexity. For an interview assignment and startup MVP, APScheduler is the faster path to a working, clean system. I still modeled retries in a separate table so migration to Celery later is straightforward.

### 12. How do you handle failure scenarios safely?

I isolate external providers behind integration clients, use explicit exceptions, store internal state before calling providers, and queue retries for transient failures. I also degrade gracefully when OpenAI is not configured.

## Deep FastAPI questions

### Q: How are dependencies handled?

I use FastAPI dependency injection for DB sessions. That keeps session lifecycle consistent and prevents routes from constructing their own infrastructure. The service layer receives `AsyncSession` explicitly, which is easy to test.

### Q: Where would authentication go?

I would add an auth dependency in the API layer and keep authorization decisions near the route or service boundary, depending on complexity. For example, admin dashboard routes could depend on a JWT auth module or API key middleware.

### Q: Why centralized exception handling?

It gives consistent error payloads, reduces repeated try/except blocks, and ensures unexpected exceptions are logged without exposing internals to clients.

## Vapi-specific discussion questions

### Q: How would you protect the webhook?

Use a shared secret or provider signature validation, require HTTPS, and make webhook processing idempotent. If Vapi retries a webhook event, we should safely update the same call record rather than duplicate anything.

### Q: What if Vapi payload shape changes?

That is exactly why the provider is isolated behind `VapiClient` and the webhook schema. We can adapt the boundary layer without rewriting business services.

## DB optimization questions

### Q: How would you improve dashboard performance later?

I would stop aggregating from raw `call_logs` for every request and instead populate `analytics_daily` with scheduled rollups. That keeps the live dashboard fast even when call volume grows significantly.

### Q: How would you support millions of call logs?

I would consider partitioning by date, archiving older transcripts to lower-cost storage, using pre-aggregated analytics, and possibly moving large transcript search workloads to OpenSearch if needed.
