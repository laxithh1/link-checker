from prometheus_client import Counter, Histogram

# How many requests, split by endpoint and HTTP status code
REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
)

# How long requests take, in seconds
LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "path"],
)

# How many links were judged safe or suspicious
VERDICTS = Counter(
    "link_checks_total",
    "Links checked, by verdict",
    ["verdict"],
)
