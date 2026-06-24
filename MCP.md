# Nolio MCP Server

Local MCP server in Python to help coach athletes via Claude.

## Stack

- **MCP lib**: `mcp` (Anthropic Python SDK)
- **Transport**: stdio (local use only)
- **Token storage**: `~/.nolio/tokens.json`
- **OAuth callback**: local HTTP server at `http://localhost:8765/callback`

## File structure

```
nolio_mcp/
├── server.py   # MCP entry point, tool declarations
├── auth.py     # OAuth 2.0 flow + automatic token refresh
├── client.py   # Nolio API wrapper (requests + error handling)
└── config.py   # loads credentials from .env
```

## Credentials

Stored in `.env` (git-ignored), loaded via `python-dotenv`:

```
NOLIO_CLIENT_ID=<your_client_id>
NOLIO_CLIENT_SECRET=<your_client_secret>
NOLIO_REDIRECT_URI=http://localhost:8765/callback
NOLIO_TOKEN_PATH=~/.nolio/tokens.json
```

---

## Phase 1 — Authentication

### Flow

1. `nolio_auth` (MCP tool)
   - generates the authorization URL with a random `state`
   - starts a local HTTP server on port 8765
   - opens the browser automatically
   - waits for the callback (`code` + `state`)
   - verifies `state` matches
   - exchanges the code for `access_token` + `refresh_token`
   - saves to `~/.nolio/tokens.json`
   - stops the local server

### Automatic refresh

- `client.py` checks `expires_at` before every API call
- If expired → silent refresh → updates the token file
- If refresh fails (400) → raises a clear error: "Re-authentication required, run nolio_auth"

### `tokens.json` format

```json
{
  "access_token": "...",
  "refresh_token": "...",
  "expires_at": 1234567890
}
```

---

## Phase 2 — Profile & workout reads

### Tools

| MCP tool              | Nolio endpoint                  | Parameters                            |
|-----------------------|---------------------------------|---------------------------------------|
| `get_profile`         | `/api/get/user/`                | —                                     |
| `get_athletes`        | `/api/get/athletes/`            | `limit` (default 30)                  |
| `get_workouts`        | `/api/get/training/`            | `athlete_id` (opt), `from`, `to`, `limit` |
| `get_workout_detail`  | `/api/get/training/info/`       | `id`                                  |
| `get_planned_workouts`| `/api/get/planned/training/`    | `athlete_id` (opt), `from`, `to`, `limit` |

### Conventions

- All tools return raw JSON (Claude handles interpretation)
- Nolio errors are propagated with status code + message
- `athlete_id` omitted = data for the coach (token owner)

---

## Phase 3 — Reply to an athlete comment

### Tool

| MCP tool       | Nolio endpoint                      | Parameters                          |
|----------------|--------------------------------------|--------------------------------------|
| `reply_to_workout` | `/api/create/training/message/`  | `content`, `workout_id` or `id_partner`, `athlete_id` (opt) |

### Conventions

- `content`: message text, max 10,000 characters
- `workout_id` (→ `id_training`) or `id_partner`: one of the two is required to identify the training
- `athlete_id` omitted = reply as the coach on their own workout thread
- Schema confirmed against [Training-Message-Create](https://github.com/NolioApp/NolioAPI-Documentation/wiki/Training-Message-Create)
- No "list messages" endpoint exists yet in `client.py`; the comment text comes from `get_workout_detail` (or a future webhook on `Training` updates) — Claude reads it from context, this tool only sends the reply

---

## Phase 4 — Records

### Tool

| MCP tool      | Nolio endpoint        | Parameters                                                                 |
|---------------|------------------------|-----------------------------------------------------------------------------|
| `get_records` | `/api/get/records/`    | `cat`, `record_type`, `from_date` (opt), `to_date` (opt), `sports` (opt), `items` (opt), `athlete_id` (opt) |

### Conventions

- `cat` ∈ `{ppr, phrr, par, ptr, pvar, pcadr}`
- `record_type` ∈ `{time, distance}`
- `sports` / `items`: comma-separated strings (e.g. `"9,23"`, `"300,1200"`)
- `athlete_id` omitted = coach's own records
- **Rate limit**: 20 req/min on this endpoint specifically (stricter than the rest of the API, see CLAUDE.md) — no client-side throttling implemented yet, errors surface as a 429 via `_raise_for_status`
- Schema confirmed against [Get-Records](https://github.com/NolioApp/NolioAPI-Documentation/wiki/Get-Records)

---

## Decisions

- No PKCE (server-side local flow, `client_secret` never exposed)
- No database: JSON file is enough for solo use
- No URL versioning (see CLAUDE.md rules)
