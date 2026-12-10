# Architecture

The API is a modular monolith with inward-facing dependencies.
Domain and application packages are reserved for business rules and use cases.
Infrastructure owns database configuration and SQLAlchemy connections.
Liveness is independent of PostgreSQL; readiness executes SELECT 1.
Synchronous database access keeps the initial implementation simple.
The initial migration is an empty baseline, not a business schema.
