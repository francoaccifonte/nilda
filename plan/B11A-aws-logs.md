# B11A — AWS logs

## Scope
- CloudWatch log group (retention 30d); app containers on AWS log to it (awslogs driver).
- Instance role: CloudWatch logs write.

## Acceptance criteria
- A request's log line in CloudWatch carries `request_id`; the same id is returned in the `X-Request-ID` header.
- `make plan ENV=aws` shows no diff after apply.

## Handoff notes
