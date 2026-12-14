# B1C — Invites

## Scope
- Owner creates an invite link and shares it by hand; whoever opens it signs up or logs in and joins the household.

## Acceptance criteria
- Owner creates an invite link; a second user opens it, signs up and sees the same household.

## Handoff notes
- A user can belong to many households. `accounts.public.households`: `memberships_of` / `membership_of` replace `household_of`.
- Active household: session key `household_id`; `services.active_membership` falls back to the only one. `request.household` is `None` while several await a pick.
- Endpoints: `POST households/{id}/select|invites`, `GET invites/{token}`, `POST invites/{token}/signup|accept`. `auth/me` returns `household` (with `role`) and `households`.
- Invite page: `/accounts/invite/<token>/`. Tokens are redacted from logs (`nilda/logging.py`); keep them under an `/invite(s)/` path segment.
