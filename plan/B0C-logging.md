# B0C — Structured logging

## Scope
- structlog JSON logging to stdout with `request_id` middleware (from `X-Request-ID` or generated).

## Acceptance criteria
- A request's log line carries `request_id`; the same id is returned in the `X-Request-ID` header.
- A request sending `X-Request-ID` gets that id back and logged.

## Handoff notes
- `nilda/logging.py` holds `LOGGING` (stdlib root logger -> JSON on stdout) and `configure()`; both are applied in `nilda/settings.py`. Django and stdlib loggers emit the same JSON with `request_id`.
- `RequestIdMiddleware` (`nilda/middleware.py`) accepts `X-Request-ID` matching `[A-Za-z0-9._-]{1,128}`, otherwise generates a uuid4 hex; logs one `request` line (`method`, `path`, `status`, `duration_ms`).
- Gunicorn (B0G) must log through this config (`--logconfig-dict`/default root handler) so its lines are JSON too.
