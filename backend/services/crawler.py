from urllib import response

import httpx
from bs4 import BeautifulSoup
from typing import List, Tuple
from core.config import settings
from utils.url_utils import resolve_url, is_same_domain, normalize_url


HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; SEOAuditBot/1.0)"
}

async def fetch_page(url: str) -> Tuple[int, str, float]:
    """ Fetch a page and return (status_code, html_content, size_kb) """
    try:
        async with httpx.AsyncClient(
            timeout=settings.CRAWL_TIMEOUT,
            follow_redirects=True,
            headers=HEADERS,
        ) as client:
            response = await client.get(url)
            size_kb = len(response.content)/1024
            return response.status_code, response.text, round(size_kb, 2)
    except Exception as e:

        print(f"[FETCH ERROR] {url} → {str(e)}")
        return 0, "", 0.0


def extract_nav_links(base_url: str, html: str) -> List[str]:
    """
        Extract links from main navigation only.
        Strategy:
          1. Look for <nav> tags
          2. Look for elements with role='navigation'
          3. Look for common header/nav class names
    """

    soup = BeautifulSoup(html, "lxml")
    nav_elements = []

    # Strategy 1: <nav> tags
    nav_elements += soup.find_all("nav")

    # Strategy 2: role="navigation"
    nav_elements += soup.find_all(attrs={"role": "navigation"})

    # Strategy 3: common class/id names in header
    for tag in soup.find_all(["div", "ul", "header"]):
        classes = " ".join(tag.get("class", []))
        tag_id = tag.get("id", "")
        combined = (classes + " " + tag_id).lower()
        if any(k in combined for k in ["nav", "menu", "navbar", "main-nav", "primary-nav"]):
            nav_elements.append(tag)

    # Collect all hrefs from found nav elements
    seen = set()
    links = []
    for nav in nav_elements:
        for a_tag in nav.find_all("a", href=True):
            href = a_tag["href"]
            resolved = resolve_url(base_url, href)
            if not resolved:
                continue
            if not is_same_domain(base_url, resolved):
                continue
            if resolved == normalize_url(base_url):
                continue
            if resolved not in seen:
                seen.add(resolved)
                links.append(resolved)
    return links[:settings.MAX_PAGES]