import asyncio
import uuid
from datetime import datetime
from models.audit import AuditRecord, AuditStatus, AuditSummary
from services.crawler import fetch_page, extract_nav_links
from services.auditor import audit_page
from db.repository import audit_repository

def generate_audit_id() -> str:
    return str(uuid.uuid4())


async def run_audit(audit_id: str, url: str) -> None:
    """
        Main audit orchestration:
        1. Fetch homepage
        2. Extract nav links
        3. Audit each page concurrently
        4. Build summary
        5. Save results
    """

    audit = audit_repository.get_by_id(audit_id)

    try:
        audit.status = AuditStatus.RUNNING
        audit_repository.update(audit)

        # Step 2 : Fetch Homepage
        status_code, html, size_kb = await fetch_page(url)

        if status_code == 0 or not html:
            audit.status = AuditStatus.FAILED
            audit.error = "Could not reach the provided URL"
            audit_repository.update(audit)
            return

        # Step 3: Extract nav links
        nav_links = extract_nav_links(url, html)

        # Always include homepage itself
        all_urls = [url] + nav_links

        # Step 4: Audit all pages concurrently
        tasks = [audit_page(page_url) for page_url in all_urls]
        pages = await asyncio.gather(*tasks)

        # Step 5: Build summary
        summary = AuditSummary(
            missing_title=sum(
                1 for p in pages
                if "TITLE_MISSING" in p.issues
            ),
            missing_meta_description=sum(
                1 for p in pages
                if "META_DESC_MISSING" in p.issues
            ),
            multiple_h1=sum(
                1 for p in pages
                if "MULTIPLE_H1" in p.issues
            ),
            noindex_pages=sum(
                1 for p in pages
                if "NOINDEX_DETECTED" in p.issues
            ),
            non_200_pages=sum(
                1 for p in pages
                if "NON_200_STATUS" in p.issues
            ),
        )

        # Step 6: Update and save audit

        audit.status = AuditStatus.COMPLETED
        audit.completed_at = datetime.utcnow()
        audit.pages_crawled = len(pages)
        audit.summary = summary
        audit.pages = list(pages)
        audit_repository.update(audit)

    except Exception as err:
        audit.status = AuditStatus.FAILED
        audit.error = str(err)
        audit_repository.update(audit)


def create_audit(url: str) -> AuditRecord:
    """Create a new audit record and save it"""
    audit_id = generate_audit_id()
    audit = AuditRecord(
        audit_id=audit_id,
        url=str(url),
        status=AuditStatus.PENDING,
        created_at=datetime.utcnow()
    )
    audit_repository.save(audit)
    return audit