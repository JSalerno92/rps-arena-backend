# Players and avatars — API contract

Apply Alembic migrations through 0003. GET /api/v1/avatars returns objects
with `id`, `emoji` and `label`. IDs encode Unicode code points in lowercase
hexadecimal, prefixed by `u-` (for example `u-1f476`). They do not depend on
catalog order. This replaces the preview array of strings. Player requests
and responses retain the `avatar` Unicode string; the frontend selects an
object by ID and submits its emoji. Gender and avatar are independent.

POST /api/v1/players requires a UUID Idempotency-Key header. Keys are scoped
to player creation; normalized request content and the original response are
stored atomically. Replays return 201 and the original snapshot; conflicts
return 409. Keys are retained indefinitely. List pagination uses limit and
offset. GET and PATCH /api/v1/players/{player_id} use UUIDs. Explicit null
updates are rejected. HTTP and validation errors use application/problem+json.
Readiness retains its separate JSON status response.

Limitations: no authentication, avatar catalog is curated rather than exhaustive,
concurrent PATCH requests can overwrite each other. Game logic is
implemented in the matches API. The Starlette/httpx deprecation warning remains pending dependency
compatibility validation.
