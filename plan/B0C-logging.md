# B0C — Structured logging

## Scope
- structlog JSON logging to stdout with `request_id` middleware (from `X-Request-ID` or generated).

## Acceptance criteria
- A request's log line carries `request_id`; the same id is returned in the `X-Request-ID` header.
- A request sending `X-Request-ID` gets that id back and logged.

## Handoff notes
