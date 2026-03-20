# RIDP Platform & Form Backend - Engineering Issue Register

This document contains actionable issue tickets for the identified gaps, risks, and technical debt in the project. These should be imported into the GitHub issue tracker.

---

## Workstream: Core Reliability & Logic

### Issue 1: Fix blocking loop in event listener preventing multiple topic subscriptions
**Category**: Logic Bug / Reliability  
**Severity**: Critical  
**Priority**: High  
**Problem**: The `start_consumers` function in `workers/event_listener.py` calls `event_bus.subscribe` sequentially for multiple topics. Since `subscribe` enters a blocking `while True` loop, only the first topic (`form.submitted`) is ever listened to. The second topic (`form.indexed`) is ignored.  
**Affected Components**: `workers/event_listener.py`, `services/event_bus.py`  
**Success Criteria**: The event listener worker can simultaneously consume events from all subscribed topics.  
**Suggested Direction**:
- Refactor `EventBus.subscribe` to either take a list of topics.
- OR use separate threads/processes for each subscription.
- OR implement a non-blocking consumer polling logic that can multiplex between streams.

### Issue 2: Fix DuckDB file locking in multi-worker environments
**Category**: Performance / Reliability  
**Severity**: High  
**Priority**: High  
**Problem**: `AnalyticsStreamService` opens a direct connection to a DuckDB file. In a production environment with multiple Celery workers, multiple processes will attempt to open the same file simultaneously, causing `IOException` or data corruption because DuckDB allows only one writer.  
**Affected Components**: `services/analytics_stream_service.py`  
**Success Criteria**: Multiple background workers can concurrently export analytics data to the OLAP store without file locking errors.  
**Suggested Direction**:
- Use DuckDB in `MOTHERDUCK` mode or a centralized database.
- OR implement a single-threaded "Analytics Writer" worker that consumes from a dedicated queue.
- OR switch to an OLAP engine that supports concurrent writes (e.g., ClickHouse).

### Issue 3: Implement connection pool management for dynamic tenant databases
**Category**: Architecture / Scalability  
**Severity**: High  
**Priority**: Medium  
**Problem**: The `tenant_db` middleware registers a new MongoDB connection alias for every new `X-Organization-ID` it encounters. These connections are never closed or evicted from the `mongoengine.connection._connections` registry. This will eventually leak memory and file descriptors as the number of tenants grows.  
**Affected Components**: `middleware/tenant_db.py`  
**Success Criteria**: Tenant database connections are managed via a LRU cache or pooled system with automatic cleanup.  
**Suggested Direction**:
- Implement a capped collection registry for tenant connections.
- Ensure the middleware explicitly switches model contexts for the duration of the request using `switch_db`.

---

## Workstream: Security Hardening

### Issue 4: Fix SQL Injection vulnerability in ClickHouse analytics trends
**Category**: Security  
**Severity**: Critical  
**Priority**: High  
**Problem**: The `get_submission_trends` method in `AnalyticsStreamService` interpolates the `organization_id` directly into a raw SQL query string. A malicious user could provide a crafted `X-Organization-ID` or JWT claim to execute arbitrary SQL commands on the OLAP store.  
**Affected Components**: `services/analytics_stream_service.py`  
**Success Criteria**: All OLAP queries use parameterized inputs or a secure query builder.  
**Suggested Direction**: Use the `clickhouse_driver` or `duckdb` parameter binding syntax (`?` or `%(name)s`).

### Issue 5: Prevent organization ID spoofing in rate limiter
**Category**: Security  
**Severity**: High  
**Priority**: High  
**Problem**: `tenant_aware_key_func` in `extensions.py` trusts the `X-Organization-ID` header if it is present, even if it doesn't match the authenticated user's organization in their JWT. This allows attackers to bypass their own rate limits or cause DoS for other tenants.  
**Affected Components**: `extensions.py`  
**Success Criteria**: The rate limiter key is derived strictly from the verified JWT claims, or the header is validated against the JWT before use.  
**Suggested Direction**: Modify `tenant_aware_key_func` to prioritize `get_jwt()["organization_id"]` and ignore the header unless it's a verified internal/admin request.

### Issue 6: Prevent silent decryption failures in LocalKMSProvider
**Category**: Security / Data Integrity  
**Severity**: Medium  
**Priority**: Medium  
**Problem**: The `decrypt` method in `LocalKMSProvider` catches all exceptions and returns the original `cipher_text` if decryption fails. This causes the system to treat corrupted or mis-keyed encrypted data as plaintext, potentially returning garbage to the user without any warning or error.  
**Affected Components**: `utils/encryption.py`  
**Success Criteria**: Decryption failures (e.g., `InvalidToken`) are logged as high-priority errors and either re-raised or handled gracefully without returning garbage.  
**Suggested Direction**: Catch specific `cryptography.fernet.InvalidToken` errors and distinguish between "data is not a Fernet token" and "decryption failed with current keys".

---

## Workstream: Technical Debt & Tooling

### Issue 7: Implement full Schema Migration runner
**Category**: Tech-Debt / DevEx  
**Severity**: Medium  
**Priority**: Medium  
**Problem**: The current `migrate_schema` command in `manage.py` is a skeleton that only prints a message. There is no logic to track which migrations have been run or to execute the `up`/`down` methods of the migration classes.  
**Affected Components**: `scripts/manage.py`, `scripts/schema_migrations/`  
**Success Criteria**: `python manage.py migrate_schema` correctly identifies pending migrations and executes them, tracking state in a `schema_versions` collection.  
**Suggested Direction**: Implement a migration registry and a version tracker in MongoDB.

### Issue 8: Standardize API Error Handlers across all Blueprints
**Category**: Tech-Debt / API Consistency  
**Severity**: Low  
**Priority**: Medium  
**Problem**: While a global error handler exists in `app.py`, many routes still use manual `try/except` blocks returning inconsistent JSON shapes for errors.  
**Affected Components**: `routes/v1/*.py`  
**Success Criteria**: All blueprints rely on the centralized error handling middleware, and all API errors follow the `{ "success": false, "error": "...", "details": ... }` shape.  
**Suggested Direction**: Remove redundant `try/except` blocks in routes and use custom exceptions (e.g., `ValidationError`, `NotFoundError`) that are handled globally.

---

## Workstream: Testing & Observability

### Issue 9: Add Unit/Integration tests for EventBus and Analytics Pipeline
**Category**: Testing  
**Severity**: Medium  
**Priority**: High  
**Problem**: Core platform features added in the v2 evolution (Durable Event Bus, OLAP Export, Vector Re-indexing) have no unit or integration tests. These are critical paths for data durability and analytics accuracy.  
**Affected Components**: `services/event_bus.py`, `services/analytics_stream_service.py`, `services/event_replay_service.py`  
**Success Criteria**: Tests exist that use `testcontainers` to verify EventBus DLQ behavior, replay accuracy, and OLAP data consistency.  

### Issue 10: Enhance Tracing with custom spans for Business Logic
**Category**: Observability  
**Severity**: Low  
**Priority**: Medium  
**Problem**: OpenTelemetry is initialized for Flask and Celery, but business-critical logic (encryption, workflow evaluation, AI inference) does not have custom spans. This makes it difficult to debug performance bottlenecks or failures deep in the service layer.  
**Affected Components**: `services/*.py`  
**Success Criteria**: Critical methods in `FormResponseService`, `WorkflowService`, and `AIService` use the `@tracer.start_as_current_span` decorator or similar.  

---

## Summary of Backlog

| Workstream | Critical | High | Medium | Low |
| :--- | :---: | :---: | :---: | :---: |
| Core Reliability | 1 | 1 | 1 | 0 |
| Security Hardening | 1 | 1 | 1 | 0 |
| Testing/CI | 0 | 1 | 0 | 0 |
| Tech-Debt/DevEx | 0 | 0 | 2 | 0 |
| Observability | 0 | 0 | 0 | 1 |
| **Total** | **3** | **4** | **4** | **1** |
