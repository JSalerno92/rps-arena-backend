# Matches API

All paths use `/api/v1`. POST requests require a UUID `Idempotency-Key`.
Create a match with `mode`, `player_one_id`, and `player_two_id` (PvP only).
POST `/matches/{id}/rounds` with `player_one_choice` and, for PvP only,
`player_two_choice`. Choices are rock, paper, scissors. Responses include
`round` and `match`, with scores derived from stored rounds. GET `/matches`,
`/matches/{id}`, and `/matches/{id}/rounds` expose persisted data. Lists use
limit (20 default, 100 maximum) and offset (0 default).

Two wins complete a match; draws are recorded but do not count. Rematches
are independent creations. PvE uses injectable secrets.choice. Local PvP
assumes fair play; browser state is not protected from inspection.

Creation keys are scoped globally to match creation; round keys are scoped
per match. Successful responses are stored in the same transaction as writes.
A unique key serializes retries; a PostgreSQL row lock serializes rounds.
Conflicting payloads return 409. No round updates or deletes are exposed.
Keys are retained indefinitely. Match lists can observe concurrent updates;
history filters and statistics are available since 0.4.0.

Release candidate: PostgreSQL integration, concurrent round tests,
formatting, static analysis and coverage gates require target validation.
