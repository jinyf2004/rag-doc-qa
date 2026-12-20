# Integrations

## Supported integrations

Acme Cloud ships first-party integrations for Slack, Zapier and GitHub
Actions. Integrations are enabled per workspace under **Settings →
Integrations**.

## Webhooks

Subscribe to events on the **Webhooks** tab. Available events:

- `job.created` — a new job was queued
- `job.completed` — a job finished successfully
- `job.failed` — a job failed after all retries

Every delivery is signed with an `X-Acme-Signature` header (HMAC-SHA256 of
the raw request body using the webhook secret).

## Failed webhook retries

If your endpoint does not respond with HTTP 200 within 10 seconds, the
delivery is retried 3 times with exponential backoff after 1, 5 and 25
minutes. After 3 failed retries the delivery is marked as failed and you
will see it in the delivery logs.

## Slack integration setup

1. Open **Settings → Integrations → Slack**.
2. Click **Connect to Slack** and choose a channel.
3. Choose which events should be posted to the channel.
