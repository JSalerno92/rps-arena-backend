# Frontend integration contract — 0.5.0

Use the versioned `openapi.json` as the schema source. Base URL for local
Vite development: `http://127.0.0.1:8000/api/v1`. Configure it through the
frontend environment, not a hard-coded production URL.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | /avatars | Catalog of stable IDs, emoji and labels |
| POST | /players | Register a player |
| GET | /players | List players |
| GET/PATCH | /players/{player_id} | Read or edit a player |
| POST | /matches | Create a match or rematch |
| GET | /matches | Filtered match history |
| GET | /matches/{match_id} | Current match and score |
| POST | /matches/{match_id}/rounds | Submit moves |
| GET | /matches/{match_id}/rounds | Round history |
| GET | /players/{player_id}/statistics | Player statistics |

All POST operations require a UUID `Idempotency-Key`. Generate one with
`crypto.randomUUID()` per intended operation; reuse it and the identical
payload for retries. Generate a new key for a new round or rematch.
Successful replays return the original response, not the current match state.
Fetch current state after a delayed replay if necessary.

Create PvE with `{"mode":"pve","player_one_id":"UUID"}`; omit the second
player. For PvP set mode to `pvp` and supply a distinct `player_two_id`.
Submit `{"player_one_choice":"rock"}` for PvE. For PvP also supply
`player_two_choice`. Do not send explicit null for the second move.
The server returns `round` and `match`. Render scores and winner from the
response; do not implement authoritative game rules in the client.

Lists are arrays, with limit 20 by default (1–100) and offset 0 by default.
Match filters: `player_id`, `mode`, `status`; combine with AND. Statistics
accept optional `mode`. Win percentage is 0–100 and uses completed matches.
Round statistics include ongoing matches. Dates are UTC ISO 8601 strings.

Handle 404, 409 and 422 Problem Details responses. Disable duplicate submit
while pending; preserve retry keys on network failures. Local PvP submits
both choices together and relies on fair play. CORS permits local Vite origins
by default; configure additional trusted origins via `CORS_ORIGINS`.
