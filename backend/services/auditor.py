from bs4 import BeautifulSoup
from typing import List
from urllib.parse import urlparse

from core.config import settings
from models.audit import PageResult, PageIssue
from services.crawler import fetch_page
from utils.url_utils import is_same_domain


def check_page(url: str, status_code: int, html: str, size_kb: float) -> PageResult:
    """Run all SEO checks on a single page"""
    soup = BeautifulSoup(html, "lxml")
    issues: List[PageIssue] = []

    # --- Title ---
    title_tag = soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag else None
    title_length = len(title) if title else 0

    if not title:
        issues.append(PageIssue.TITLE_MISSING)
    elif title_length < settings.TITLE_MIN:
        issues.append(PageIssue.TITLE_TOO_SHORT)
    elif title_length > settings.TITLE_MAX:
        issues.append(PageIssue.TITLE_TOO_LONG)

    # --- Meta Description ---
    meta_tag = soup.find("meta", attrs={"name": "description"})
    meta_desc = meta_tag["content"].strip() if meta_tag and meta_tag.get("content") else None
    meta_desc_length = len(meta_desc) if meta_desc else 0

    if not meta_desc:
        issues.append(PageIssue.META_DESC_MISSING)
    elif meta_desc_length < settings.META_DESC_MIN:
        issues.append(PageIssue.META_DESC_TOO_SHORT)
    elif meta_desc_length > settings.META_DESC_MAX:
        issues.append(PageIssue.META_DESC_TOO_LONG)

    # --- H1 ---
    h1_tags = soup.find_all("h1")
    h1_count = len(h1_tags)

    if h1_count == 0:
        issues.append(PageIssue.MISSING_H1)
    elif h1_count > 1:
        issues.append(PageIssue.MULTIPLE_H1)

    # --- Canonical ---
    canonical_tag = soup.find("link", attrs={"rel": "canonical"})
    canonical_present = canonical_tag is not None

    if not canonical_present:
        issues.append(PageIssue.CANONICAL_MISSING)

    # --- Noindex ---
    robots_meta = soup.find("meta", attrs={"name": "robots"})
    noindex = False
    if robots_meta and robots_meta.get("content"):
        noindex = "noindex" in robots_meta["content"].lower()

    if noindex:
        issues.append(PageIssue.NOINDEX_DETECTED)

    # --- HTTP Status ---
    if status_code != 200:
        issues.append(PageIssue.NON_200_STATUS)

    # --- Page Size ---
    if size_kb > settings.MAX_PAGE_SIZE_KB:
        issues.append(PageIssue.PAGE_TOO_LARGE)

    # --- Internal Links ---
    base_domain = urlparse(url).netloc
    internal_links = 0
    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"]
        if href.startswith("/") or base_domain in href:
            internal_links += 1

    return PageResult(
        url=url,
        status_code=status_code,
        title=title,
        title_length=title_length,
        meta_description=meta_desc,
        meta_description_length=meta_desc_length,
        h1_count=h1_count,
        canonical_present=canonical_present,
        noindex=noindex,
        page_size_kb=size_kb,
        internal_links=internal_links,
        issues=[issue.value for issue in issues]
    )


async def audit_page(url: str) -> PageResult:
    """Fetch and audit a single page"""
    status_code, html, size_kb = await fetch_page(url)

    if status_code == 0:
        return PageResult(
            url=url,
            status_code=0,
            issues=[PageIssue.NON_200_STATUS.value]
        )

    return check_page(url, status_code, html, size_kb)
