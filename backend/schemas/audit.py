from pydantic import BaseModel, HttpUrl
from typing import List, Optional
from datetime import datetime
from models.audit import AuditStatus, AuditSummary, PageResult

class AuditRequest(BaseModel):
    url: HttpUrl

    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://example.com"
            }
        }

class AuditStartResponse(BaseModel):
    audit_id: str
    status: AuditStatus
    message: str


class AuditResultResponse(BaseModel):
    audit_id: str
    url: str
    status: AuditStatus
    created_at: datetime
    completed_at: Optional[datetime] = None
    pages_crawled: int
    summary: AuditSummary
    pages: List[PageResult]
    error: Optional[str] = None

