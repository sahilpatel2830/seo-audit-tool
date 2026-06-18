from urllib.parse import urlparse, urljoin
import tldextract

def normalize_url(url: str) -> str:
    """Remove trailing slash and fragments from URL"""
    parsed = urlparse(url)
    clean = parsed._replace(fragment="")
    return clean.geturl().rstrip("/")


def get_domain(url: str) -> str:
    """Get domain from URL"""
    expected_domain = tldextract.extract(url)
    return f"{expected_domain.domain}.{expected_domain.suffix}"


def is_same_domain(base_url: str, target_url: str) -> bool:
    """Check if target url is same as base url"""
    return get_domain(base_url) == get_domain(target_url)


def resolve_url(base_url: str, href: str) -> str | None:
    """Convert relative URL to absolute URL"""

    try:
        if not href:
            return None
        if href.startswith(("mailto:", "tel:", "javascript:", "#")):
            return None
        resolved = urljoin(base_url, href)
        parsed = urlparse(resolved)
        if parsed.scheme not in ("http", "https"):
            return None
        return normalize_url(resolved)
    except Exception:
        return None

