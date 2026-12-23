# free-router

Self-hosted OpenAI-compatible API gateway fronting free LLM providers with automatic health checking, failover, and cooldown management.

## Features

- **OpenAI-compatible API** — drop-in replacement for `/v1/chat/completions` and `/v1/models`
- **Automatic failover** — routes requests to the least-recently-used healthy provider; retries on failure
- **Health sweeps** — daily automated checks (3x at 5:00 AM) + manual test-all from the dashboard
- **Cooldown system** — failing routes enter a 10-min cooldown; 3 consecutive failures trigger 24h manual review
- **Input token caps** — per-route `max_input_tokens` prevents upstream "token exceed" errors
- **SSE streaming** — transparently proxies streaming responses without buffering
- **Web dashboard** — manage providers, groups, routes, and view logs at `http://localhost:8765/`
- **Authentication** — optional API key auth (`FREE_ROUTER_API_KEY`) and basic auth for the web UI
- **Windows service** — auto-starts on boot via Task Scheduler; dynamic port selection

## Setup

```bash
pip install fastapi uvicorn httpx pyyaml apscheduler
python router.py
```

The dashboard is available at `http://127.0.0.1:8765/`.

## Configuration

### Environment Variables

| Variable | Description |
|----------|-------------|
| `FREE_ROUTER_PORT` | Port to listen on (default: 8765) |
| `FREE_ROUTER_BIND` | Bind address (default: 127.0.0.1) |
| `FREE_ROUTER_API_KEY` | If set, `/v1/*` endpoints require `Authorization: Bearer <key>` |
| `FREE_ROUTER_UI_USER` | Web UI basic auth username |
| `FREE_ROUTER_UI_PASS` | Web UI basic auth password |

### providers.yml

Define model groups, providers, and input caps. Routes use the `provider/model` format:

```yaml
groups:
  free-fast:
    - bai/model-name

providers:
  bai:
    baseUrl: https://api.example.com/v1
    apiKeyEnv: FREE_ROUTER_PROVIDER_BAI_API_KEY
    cooldown_minutes: 10

route_overrides:
  bai/model-name: { max_input_tokens: 32000 }
```

#### Provider API keys

`providers.yml` stores only the name of an environment variable, never the API key itself.
Set the variable in the process environment before starting the router. On PowerShell:

```powershell
$env:FREE_ROUTER_PROVIDER_BAI_API_KEY = "<key from the provider dashboard>"
python router.py
```

The checked-in provider configuration uses these variable names:
`FREE_ROUTER_PROVIDER_VYCEAI_API_KEY`, `FREE_ROUTER_PROVIDER_INFERX_API_KEY`,
`FREE_ROUTER_PROVIDER_BAI_API_KEY`, and `FREE_ROUTER_PROVIDER_OPENCODE_ZEN_API_KEY`.
Do not put real key values in `providers.yml`, source control, or screenshots. If a configured
variable is missing, the provider test fails locally without making an upstream request.

## Universal Endpoint (OpenAI + Anthropic)

**Base URL:** `http://127.0.0.1:8765/v1` — works for *any* agent (OpenAI or Anthropic). See `docs/UNIVERSAL_GUIDE.md` and `C:\Users\gokoq\Documents\free-router\CONNECT.md` for copy-paste configs (OpenCode, OMP, Cursor, Continue, Cline, generic SDKs).

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/v1/models` | List available model groups |
| `POST` | `/v1/chat/completions` | Chat completions (OpenAI-compatible) |
| `POST` | `/v1/messages` | Messages (Anthropic-compatible) — same models, same failover |
| `POST` | `/v1/messages/count_tokens` | Anthropic token count (estimate) |
| `GET` | `/v1/_status` | Per-route health status |
| `GET` | `/v1/_health` | Per-group health summary |
| `GET` | `/v1/_dashboard` | Full dashboard JSON |
| `POST` | `/v1/_test/{route}` | Test a single route |
| `POST` | `/v1/_test_all` | Test all routes (parallel) |
| `GET` | `/api/ping` | Liveness check |

## Tests

```bash
pip install pytest pytest-asyncio
pytest tests/ -v
```

## License

MIT
