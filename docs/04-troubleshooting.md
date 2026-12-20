# Troubleshooting

## I get HTTP 429 Too Many Requests

You have exceeded your plan's rate limit (30 requests per minute on Free,
120 on Pro). Retry with exponential backoff starting at 1 second and add
random jitter. The response includes a `Retry-After` header with the number
of seconds to wait.

## I get HTTP 401 Unauthorized

The API key is missing, revoked or mistyped. Check that the header is
`Authorization: Bearer <key>` and that the key starts with `acme_`. If the
key was rotated more than 24 hours ago, use the new key.

## Webhooks are not arriving

Open **Settings → Webhooks → Delivery logs** to inspect recent attempts.
Failed deliveries are retried 3 times with exponential backoff (1, 5 and 25
minutes). Verify that your endpoint returns HTTP 200 within 10 seconds.

## Where is the status page?

Current and historical incidents are published at status.acmecloud.io.
Subscribe there to receive email alerts during outages.
