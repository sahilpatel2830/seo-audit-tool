import json
import os
from typing import Optional
from models.audit import AuditRecord
from core.config import settings


class AuditRepository:

    def __init__(self):
        self.storage_path = settings.STORAGE_PATH
        os.makedirs(self.storage_path, exist_ok=True)

    def _get_file_path(self, audit_id: str) -> str:
        return os.path.join(self.storage_path, f"{audit_id}.json")

    def save(self, audit: AuditRecord) -> None:
        file_path = self._get_file_path(audit.audit_id)
        with open(file_path, "w") as f:
            f.write(audit.model_dump_json(indent=2))

    def get_by_id(self, audit_id: str) -> Optional[AuditRecord]:
        file_path = self._get_file_path(audit_id)
        if not os.path.exists(file_path):
            return None
        with open(file_path, "r") as f:
            data = json.load(f)
        return AuditRecord(**data)

    def update(self, audit: AuditRecord) -> None:
        self.save(audit)


audit_repository = AuditRepository()