# Changelog

## 0.5.0 — Release candidate

- Add configurable local frontend CORS and preflight tests.
- Add invalid participant and move validation tests.
- Add reproducible OpenAPI export and CI contract checks.
- Enforce coverage and production image build in validation.
- Complete frontend integration and testing documentation.

## 0.3.0 — Development candidate

- Add pure game rules, PvE/PvP matches, rounds and scoped idempotency.
- Add migration 0004 and match API contract.
- Target PostgreSQL and quality gates pending.


## 0.2.0

- Add player creation, retrieval, pagination and updates.
- Add stable avatar catalog identifiers and labels.
- Persist creation idempotency keys and original responses.
- Document Problem Details responses and add concurrent creation test.
- Configure writable development tool caches.

## 0.1.0

- Correct package layout and health route import.
- Add PostgreSQL configuration, readiness and migration baseline.
- Add component and PostgreSQL integration tests.

### Scaffolding validation

- Separate development and production container targets.
- Add an isolated, opt-in PostgreSQL test service.
- Preserve the resolved dependency lock and Windows host port 5433.

## 0.4.0

- Add filtered match history, player statistics and history indexes.
- Add PostgreSQL concurrency and history integration tests.
