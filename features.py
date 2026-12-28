
import ipaddress
from urllib.parse import urlparse


def extract_features(url):
    parsed = urlparse(
        url if "://" in url else "http://" + url
    )

    host = parsed.hostname or ""

    try:
        ipaddress.ip_address(host)
        has_ip = 1
    except ValueError:
        has_ip = 0

    return [
        len(url),
        len(host),
        url.count("."),
        url.count("-"),
        url.count("@"),
        url.count("?"),
        url.count("="),
        url.count("/"),
        sum(c.isdigit() for c in url),
        int(parsed.scheme == "https"),
        has_ip,
        int("login" in url.lower()),
        int("verify" in url.lower()),
        int("account" in url.lower()),
        int("secure" in url.lower()),
        len(host.split(".")),
    ]
