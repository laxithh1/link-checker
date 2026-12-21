# link-checker

A small web API that looks at a link and tells you whether it looks **safe** or **suspicious**, and why.
It checks the link's text only and never opens the link.

## What it checks

| Rule | Example that gets flagged |
|---|---|
| Not using HTTPS | `http://example.com` |
| IP address instead of a domain name | `https://192.168.1.10/login` |
| `@` hiding the real destination | `https://paypal.com@evil.com` |
| Unusually long (over 200 characters) | very long tracking links |
| Risky domain ending (`.zip`, `.xyz`, `.top`, `.click`, `.mov`) | `https://free-prize.xyz` |
| Phishing-style words | `https://example.com/secure-login` |
| Domain on the blocklist | `https://malware-example.com` |
| Look-alike letters (punycode, `xn--`) | `https://xn--pypal-4ve.com` |
| Too many subdomains (more than 4 dots) | `https://paypal.com.secure.login.evil.top` |

A link with no problems gets `"verdict": "safe"`. Any problem makes it `"suspicious"`, and the reasons are listed.

## Setup

You need Python 3.11 or newer.

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## Run the server

```bash
uvicorn app.main:app --reload
```

The server runs at http://localhost:8000. Open http://localhost:8000/docs to try the API in your browser.

## Endpoints

| Method | Path | What it does |
|---|---|---|
| GET | `/health` | Returns `{"status": "ok"}` when the server is up |
| POST | `/check` | Checks a link and returns the verdict and reasons |

### Example request

```bash
curl -X POST http://localhost:8000/check \
  -H "Content-Type: application/json" \
  -d '{"url": "http://paypal.com.secure.login.evil.top/login-verify"}'
```

Response:

```json
{
  "url": "http://paypal.com.secure.login.evil.top/login-verify",
  "verdict": "suspicious",
  "reasons": [
    "Not using HTTPS",
    "Uses a risky domain ending",
    "Contains phishing-style words",
    "Has too many subdomains"
  ]
}
```

A link that isn't a valid `http`/`https` URL gets a `400` error.

## Run the tests

```bash
python -m pytest -v
```

## Team

- **laxithh1**: project owner, opens issues and merges pull requests
- **tamer-web**: API endpoint and README
- **Hamza-Albaghdadi**: safety rules
