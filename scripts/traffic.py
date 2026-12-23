"""Sends a mix of good and bad requests, so the dashboards and logs have data.

Usage: python scripts/traffic.py [--seconds 120] [--url http://localhost:8000]
Uses only the Python standard library.
"""
import argparse
import json
import random
import time
import urllib.error
import urllib.request
from collections import Counter

SAFE = ["https://www.google.com", "https://docs.python.org", "https://github.com"]
SUSPICIOUS = [
    "http://example.com",
    "https://free-prize.xyz",
    "https://192.168.1.10/login",
    "https://xn--pypal-4ve.com",
    "http://paypal.com.secure.login.evil.top/login-verify",
]
INVALID = ["not-a-link", "ftp://example.com"]  # answered with 400
# Half of an emoji: valid JSON, but it can't be written as UTF-8. The app doesn't
# handle this yet, so it answers 500 and writes an "error" log.
BROKEN = ["https://example.com/\ud800"]


def send(base: str, path: str, body: dict | None = None) -> int:
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(
        base + path, data=data, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://localhost:8000")
    parser.add_argument("--seconds", type=int, default=120)
    args = parser.parse_args()

    statuses = Counter()
    end = time.monotonic() + args.seconds
    while time.monotonic() < end:
        kind = random.choices(
            ["safe", "suspicious", "invalid", "broken", "rules", "missing"],
            weights=[45, 30, 8, 2, 10, 5],
        )[0]
        if kind == "rules":
            status = send(args.url, "/rules")
        elif kind == "missing":
            status = send(args.url, "/does-not-exist")  # 404
        else:
            links = {"safe": SAFE, "suspicious": SUSPICIOUS, "invalid": INVALID, "broken": BROKEN}
            status = send(args.url, "/check", {"url": random.choice(links[kind])})
        statuses[status] += 1
        time.sleep(random.uniform(0.05, 0.3))

    print("Requests sent, by status code:", dict(sorted(statuses.items())))


if __name__ == "__main__":
    main()
