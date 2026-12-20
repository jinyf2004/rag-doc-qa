# Getting Started with Acme Cloud

Acme Cloud is a workflow automation API for small teams.

## Create an account

Sign up at app.acmecloud.io with your work email. New accounts start on a
14-day free trial of the Pro plan, no credit card required.

## Get your API key

1. Open the Dashboard.
2. Go to **Settings → API Keys**.
3. Click **Create Key** and copy the value shown. The full key is only shown
   once; store it in a secret manager.

## Base URL

All API requests go to:

```
https://api.acmecloud.io/v1
```

## Your first request

```bash
curl https://api.acmecloud.io/v1/jobs \
  -H "Authorization: Bearer $ACME_API_KEY"
```

## Rate limits

The Free plan allows 30 requests per minute and the Pro plan allows
120 requests per minute. Enterprise plans have custom limits negotiated
with the sales team.
