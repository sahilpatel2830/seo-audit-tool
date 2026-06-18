from enum import Enum
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class AuditStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class PageIssue(str, Enum):
    TITLE_MISSING = "TITLE_MISSING"
    TITLE_TOO_SHORT = "TITLE_TOO_SHORT"
    TITLE_TOO_LONG = "TITLE_TOO_LONG"
    META_DESC_MISSING = "META_DESC_MISSING"
    META_DESC_TOO_SHORT = "META_DESC_TOO_SHORT"
    META_DESC_TOO_LONG = "META_DESC_TOO_LONG"
    MULTIPLE_H1 = "MULTIPLE_H1"
    MISSING_H1 = "MISSING_H1"
    CANONICAL_MISSING = "CANONICAL_MISSING"
    NOINDEX_DETECTED = "NOINDEX_DETECTED"
    NON_200_STATUS = "NON_200_STATUS"
    PAGE_TOO_LARGE = "PAGE_TOO_LARGE"


class PageResult(BaseModel):
    url: str
    status_code: int
    title: Optional[str] = None
    title_length: int = 0
    meta_description: Optional[str] = None
    meta_description_length: int = 0
    h1_count: int = 0
    canonical_present: bool = False
    noindex: bool = False
    page_size_kb: float = 0.0
    internal_links: int = 0
    issues: List[str] = []


class AuditSummary(BaseModel):
    missing_title: int = 0
    missing_meta_description: int = 0
    multiple_h1: int = 0
    noindex_pages: int = 0
    non_200_pages: int = 0


class AuditRecord(BaseModel):
    audit_id: str
    url: str
    status: AuditStatus = AuditStatus.PENDING
    created_at: datetime = datetime.utcnow()
    completed_at: Optional[datetime] = None
    pages_crawled: int = 0
    summary: AuditSummary = AuditSummary()
    pages: List[PageResult] = []
    error: Optional[str] = None
