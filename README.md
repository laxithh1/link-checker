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

## Run everything with Docker

You need Docker Desktop (running) and Git.

```bash
git clone https://github.com/laxithh1/link-checker.git
cd link-checker
docker compose up -d --build
```

| What | Address |
|---|---|
| API (try it in the browser) | http://localhost:8000/docs |
| Grafana (dashboard and logs) | http://localhost:3000 (admin / admin, for local use only) |
| Prometheus | http://localhost:9090 |

Stop everything with `docker compose down`.

### Send some traffic

The graphs are empty until the app gets requests. This sends good and bad requests for two minutes (needs Python 3.10 or newer, no extra packages):

```bash
python scripts/traffic.py
```

Then open Grafana, go to **Dashboards**, and pick **Link Checker - Laith Aldarawsheh**.

### Search the logs

Use the **Log level** list at the top of the dashboard, or open **Explore**, choose **Loki** and run:

```logql
{app="link-checker"}                          # all logs
{app="link-checker", level="error"}           # only errors
{app="link-checker"} |= "not-a-link"          # lines containing some text
{app="link-checker"} | json | status = 404    # filter on a JSON field
```

## How it fits together

```mermaid
flowchart LR
    dev[Developer] -->|git push| repo[GitHub repository]
    repo --> ci[GitHub Actions: test, build, package]
    ci -->|image| ghcr[GHCR registry]
    user[User / traffic.py] -->|requests| app[link-checker API]
    prom[Prometheus + alert rules] -->|scrapes /metrics| app
    app -->|JSON logs| alloy[Grafana Alloy]
    alloy --> loki[Loki]
    grafana[Grafana] -->|queries metrics| prom
    grafana -->|queries logs| loki
```

| File | What it configures |
|---|---|
| `Dockerfile` | The app's image |
| `docker-compose.yml` | All five containers |
| `.github/workflows/ci.yml` | The pipeline: test, build, package (pushes the image from `main` only) |
| `monitoring/prometheus/` | What to scrape, and the alert rules |
| `monitoring/alloy/config.alloy` | Which logs to collect, and the `level` label |
| `monitoring/loki/loki.yml` | How logs are stored |
| `monitoring/grafana/` | Data sources and the dashboard |

## Setup without Docker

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
| GET | `/rules` | Lists the rules the checker applies |
| GET | `/metrics` | Metrics for Prometheus |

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

**Known issue:** a link containing half of an emoji (a lone surrogate such as `\ud800`) gets a `500` error, because it can't be written as UTF-8. `scripts/traffic.py` uses this to produce real `error` logs.

## Run the tests

```bash
python -m pytest -v
```

## Team

- **laxithh1** (Laith): project owner, project setup, first link rules, issues and merging
- **tamer-web** (Tamer): /check endpoint, Docker, CI pipeline, monitoring, logging and README
- **Hamza-Albaghdadi** (Hamza): punycode and subdomain rules, pull request reviews
