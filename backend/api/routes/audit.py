from fastapi import APIRouter, BackgroundTasks, HTTPException
from fastapi.responses import StreamingResponse
import io
import csv
from schemas.audit import AuditRequest, AuditStartResponse, AuditResultResponse
from services.audit_service import create_audit, run_audit
from db.repository import audit_repository

router = APIRouter(prefix="/audit", tags=["Audit"])

@router.post("", response_model=AuditStartResponse, status_code=202)
async def start_audit(request: AuditRequest, background_tasks: BackgroundTasks):
    """
        Start a new SEO audit.
        - Validates URL
        - Creates audit record
        - Runs audit in background
        - Returns audit_id immediately
    """

    audit = create_audit(str(request.url))

    background_tasks.add_task(run_audit, audit.audit_id, str(request.url))

    return AuditStartResponse(audit_id=audit.audit_id, status=audit.status, message="Audit started. Use audit_id to fetch results.")


@router.get("/{audit_id}", response_model=AuditResultResponse, status_code=200)
async def get_audit(audit_id: str):
    audit = audit_repository.get_by_id(audit_id)

    if not audit:
        raise HTTPException(
            status_code=404,
            detail=f"Audit with id '{audit_id}' not found"
        )
    return AuditResultResponse(
        audit_id=audit.audit_id,
        url=audit.url,
        status=audit.status,
        created_at=audit.created_at,
        completed_at=audit.completed_at,
        pages_crawled=audit.pages_crawled,
        summary=audit.summary,
        pages=audit.pages,
        error=audit.error
    )

@router.get("/{audit_id}/export", response_class=StreamingResponse)
async def export_audit_csv(audit_id: str):
    audit = audit_repository.get_by_id(audit_id)
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
        
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write Headers
    writer.writerow(["URL", "Status Code", "Title Length", "Meta Desc Length", "H1 Count", "Canonical", "NoIndex", "Page Size (KB)", "Internal Links", "Issues"])
    
    # Write Data
    for page in audit.pages:
        issues_str = " | ".join(page.issues) if page.issues else "None"
        writer.writerow([
            page.url, page.status_code, page.title_length, page.meta_description_length, 
            page.h1_count, page.canonical_present, page.noindex, page.page_size_kb, 
            page.internal_links, issues_str
        ])
        
    output.seek(0)
    
    headers = {
        "Content-Disposition": f"attachment; filename=seo_audit_{audit_id}.csv"
    }
    
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers=headers)