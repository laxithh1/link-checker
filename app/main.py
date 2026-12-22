import time

from fastapi import FastAPI, HTTPException, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel

from app.checker import RULES, analyze_url
from app.logging_config import setup_logging
from app.metrics import LATENCY, REQUESTS, VERDICTS

logger = setup_logging()
app = FastAPI(title="Link Checker")


class CheckRequest(BaseModel):
    url: str


@app.middleware("http")
async def log_and_measure(request: Request, call_next):
    start = time.perf_counter()
    try:
        response = await call_next(request)
        status = response.status_code
    except Exception:
        status = 500
        logger.exception("Unhandled error", extra={"path": request.url.path})
        response = Response("Internal Server Error", status_code=500)

    duration = time.perf_counter() - start
    # Use the route pattern (e.g. "/check"), not the raw URL, so metrics stay small
    route = request.scope.get("route")
    path = route.path if route else "unmatched"

    REQUESTS.labels(request.method, path, str(status)).inc()
    LATENCY.labels(request.method, path).observe(duration)

    if path != "/metrics":  # Prometheus scrapes every few seconds; don't flood the logs
        details = {
            "method": request.method,
            "path": path,
            "status": status,
            "duration_ms": round(duration * 1000, 2),
        }
        if status >= 500:
            logger.error("Request failed", extra=details)
        elif status >= 400:
            logger.warning("Bad request", extra=details)
        else:
            logger.info("Request handled", extra=details)
    return response


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/rules")
def rules():
    return {"rules": RULES}


@app.post("/check")
def check(request: CheckRequest):
    try:
        result = analyze_url(request.url)
    except ValueError as error:
        logger.warning("Invalid URL submitted", extra={"url": request.url})
        raise HTTPException(status_code=400, detail=str(error))

    VERDICTS.labels(result["verdict"]).inc()
    logger.info(
        "Link checked",
        extra={"url": request.url, "verdict": result["verdict"], "reasons": result["reasons"]},
    )
    return result


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
