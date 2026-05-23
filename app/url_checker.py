import re
import socket
from urllib.parse import urlparse

SUSPICIOUS_KEYWORDS = [
    "login",
    "verify",
    "password",
    "update",
    "free",
    "prize",
    "bonus",
    "gift",
    "confirm",
    "bank",
    "secure",
]


def normalize_url(url: str) -> str:
    if not url:
        return ""

    cleaned_url = url.strip()

    if not cleaned_url:
        return ""

    if not cleaned_url.startswith(("http://", "https://")):
        cleaned_url = "https://" + cleaned_url

    return cleaned_url


def is_valid_url(url: str) -> bool:
    if not url:
        return False

    normalized_url = normalize_url(url)
    parsed = urlparse(normalized_url)

    if parsed.scheme not in ["http", "https"]:
        return False

    if not parsed.netloc:
        return False

    if "." not in parsed.hostname and not contains_ip_address(parsed.hostname or ""):
        return False

    return True


def contains_ip_address(hostname: str) -> bool:
    if not hostname:
        return False

    pattern = r"^\d{1,3}(\.\d{1,3}){3}$"

    if re.match(pattern, hostname) is None:
        return False

    parts = hostname.split(".")

    for part in parts:
        number = int(part)
        if number < 0 or number > 255:
            return False

    return True


def count_subdomains(hostname: str) -> int:
    if not hostname:
        return 0

    parts = hostname.split(".")

    if len(parts) <= 2:
        return 0

    return len(parts) - 2


def has_suspicious_keywords(url: str) -> list[str]:
    lowered_url = url.lower()
    found_keywords = []

    for keyword in SUSPICIOUS_KEYWORDS:
        if keyword in lowered_url:
            found_keywords.append(keyword)

    return found_keywords


def has_suspicious_symbols(url: str) -> bool:
    suspicious_symbols = ["@", "%", "//http", "\\"]

    for symbol in suspicious_symbols:
        if symbol in url:
            return True

    return False


def domain_resolves(hostname: str) -> bool:
    if not hostname:
        return False

    if contains_ip_address(hostname):
        return True

    try:
        socket.getaddrinfo(hostname, None)
        return True
    except socket.gaierror:
        return False


def calculate_url_risk(url: str) -> dict:
    normalized_url = normalize_url(url)
    reasons = []
    score = 0

    if not is_valid_url(normalized_url):
        return {
            "normalized_url": normalized_url,
            "score": 100,
            "classification": "DANGEROUS",
            "reasons": ["Invalid URL format"],
        }

    parsed = urlparse(normalized_url)
    hostname = parsed.hostname or ""

    if not domain_resolves(hostname):
        score += 60
        reasons.append("Domain does not resolve in DNS")

    if parsed.scheme == "http":
        score += 20
        reasons.append("URL does not use HTTPS")

    if len(normalized_url) > 100:
        score += 15
        reasons.append("URL is very long")

    if contains_ip_address(hostname):
        score += 25
        reasons.append("URL uses an IP address instead of a domain name")

    subdomain_count = count_subdomains(hostname)

    if subdomain_count >= 3:
        score += 15
        reasons.append("URL has many subdomains")

    keywords = has_suspicious_keywords(normalized_url)

    if keywords:
        score += min(len(keywords) * 10, 30)
        reasons.append("URL contains suspicious keywords: " + ", ".join(keywords))

    if has_suspicious_symbols(normalized_url):
        score += 15
        reasons.append("URL contains suspicious symbols")

    if score <= 20:
        classification = "SAFE"
    elif score <= 50:
        classification = "SUSPICIOUS"
    else:
        classification = "DANGEROUS"

    return {
        "normalized_url": normalized_url,
        "score": score,
        "classification": classification,
        "reasons": reasons,
    }