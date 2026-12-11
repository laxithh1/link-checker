import pytest
from app.checker import analyze_url


def test_normal_https_link_is_safe():
    assert analyze_url("https://www.google.com")["verdict"] == "safe"


def test_http_is_suspicious():
    result = analyze_url("http://example.com")
    assert result["verdict"] == "suspicious"
    assert "Not using HTTPS" in result["reasons"]


def test_ip_address_is_suspicious():
    assert analyze_url("https://192.168.1.10/login")["verdict"] == "suspicious"


def test_at_symbol_trick_is_suspicious():
    assert analyze_url("https://paypal.com@evil.com")["verdict"] == "suspicious"


def test_blocklisted_domain():
    result = analyze_url("https://malware-example.com")
    assert "Domain is on the blocklist" in result["reasons"]


def test_invalid_url_raises_error():
    with pytest.raises(ValueError):
        analyze_url("not-a-link")