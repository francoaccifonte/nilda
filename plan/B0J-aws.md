# B0J — AWS environment

## Scope
- Terraform `infra/aws/`, `.terraform.lock.hcl` committed, tflint: state bootstrap as a one-time `make bootstrap`;
  VPC (default or minimal), EC2 t4g.small + EIP + SG (80/443), instance role (SSM, SSM params read). `default_tags`.
- Secrets in SSM Parameter Store.
- `deploy/compose.aws.yml`: app, postgres (EBS gp3), caddy (TLS).
- `make plan ENV=aws`, `make apply ENV=aws`, `make deploy ENV=aws` (SSM send-command: pull image, `compose up -d`, migrate, smoke-check `/healthz`).

## Acceptance criteria
- `https://<aws host>/healthz` returns `{"status":"ok","version":"<sha>"}`.
- `make plan ENV=aws` shows no diff after apply.

## Handoff notes
