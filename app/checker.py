from urllib.parse import urlparse
import ipaddress

RISKY_TLDS = (".zip", ".xyz", ".top", ".click", ".mov")
SUSPICIOUS_WORDS = ("login-verify", "account-update", "free-gift", "secure-login")
BLOCKLIST = {"malware-example.com", "phishing-test.net"}
MAX_LENGTH = 200
MAX_DOTS = 4

# Every rule the checker applies, shown by GET /rules
RULES = [
    "Not using HTTPS",
    "Uses an IP address instead of a domain name",
    "Contains '@', which can hide the real destination",
    f"URL is longer than {MAX_LENGTH} characters",
    "Uses a risky domain ending: " + ", ".join(RISKY_TLDS),
    "Contains phishing-style words",
    "Domain is on the blocklist",
    "Uses look-alike letters (punycode)",
    f"Has more than {MAX_DOTS} dots in the domain (too many subdomains)",
]


def analyze_url(url: str) -> dict:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("Invalid URL")

    host = parsed.hostname.lower()
    reasons = []

    if parsed.scheme == "http":
        reasons.append("Not using HTTPS")

    try:
        ipaddress.ip_address(host)
        reasons.append("Uses an IP address instead of a domain name")
    except ValueError:
        pass  # not an IP, which is good

    if "@" in url:
        reasons.append("Contains '@', which can hide the real destination")
    if len(url) > MAX_LENGTH:
        reasons.append("URL is unusually long")
    if host.endswith(RISKY_TLDS):
        reasons.append("Uses a risky domain ending")
    if any(word in url.lower() for word in SUSPICIOUS_WORDS):
        reasons.append("Contains phishing-style words")
    if host in BLOCKLIST:
        reasons.append("Domain is on the blocklist")
    if "xn--" in host:
        reasons.append("Uses look-alike letters (punycode)")
    if host.count(".") > MAX_DOTS:
        reasons.append("Has too many subdomains")

    verdict = "safe" if not reasons else "suspicious"
    return {"url": url, "verdict": verdict, "reasons": reasons}