# Architecture

The API is a modular monolith with inward-facing dependencies.
Domain owns player rules and avatar metadata; application owns use cases and
repository contracts. Infrastructure implements persistence.
Infrastructure owns database configuration and SQLAlchemy connections.
Liveness is independent of PostgreSQL; readiness executes SELECT 1.
Synchronous database access keeps the initial implementation simple.
The initial migration is an empty baseline, not a business schema.
