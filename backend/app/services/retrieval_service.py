from __future__ import annotations

from app.repositories.evidence_repository import EvidenceRepository
from app.services.vector_store import VectorStoreService


class RetrievalService:
    def __init__(self, evidence_repository: EvidenceRepository, vector_store: VectorStoreService) -> None:
        self.evidence_repository = evidence_repository
        self.vector_store = vector_store

    def search(self, project_id: str, query_text: str, limit: int = 5) -> list[dict]:
        ids = self.vector_store.query(project_id, query_text, limit=limit)
        evidence = {item["id"]: item for item in self.evidence_repository.list_by_project(project_id)}
        return [evidence[evidence_id] for evidence_id in ids if evidence_id in evidence]

