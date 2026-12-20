# API Authentication

## Keys and scopes

API keys start with the prefix `acme_`. Each key has one of two scopes:

- `read` — list and inspect jobs
- `write` — create, update and delete jobs

A key only has the scopes selected when it was created.

## Rotating a key

Open **Settings → API Keys**, find the key and click **Rotate**. The old key
stays valid for 24 hours after rotation so that you can deploy the new key
without downtime. Revoked keys return HTTP 401 immediately.

## Revoking a key

Click **Revoke** next to the key. Revocation cannot be undone — create a new
key instead.

## Common authentication errors

- **401 Unauthorized** — the key is missing, revoked or malformed.
- **403 Forbidden** — the key is valid but lacks the required scope.

Keep keys out of source control. Rotate any key that has been committed to a
repository.
