from __future__ import annotations

from app.core.database import get_connection
from app.utils import from_json, new_id, to_json, utc_now


class ProposalRepository:
    def upsert(self, project_id: str, final_concept_id: str | None, content: dict, docx_path: str | None = None) -> dict:
        existing = self.get_by_project(project_id)
        now = utc_now()
        if existing:
            with get_connection() as connection:
                connection.execute(
                    """
                    UPDATE proposals
                    SET final_concept_id = ?, content = ?, docx_path = ?, updated_at = ?, version = ?
                    WHERE project_id = ?
                    """,
                    (
                        final_concept_id,
                        to_json(content),
                        docx_path,
                        now,
                        existing["version"] + 1,
                        project_id,
                    ),
                )
            return self.get_by_project(project_id)
        row = {
            "id": new_id("prp"),
            "project_id": project_id,
            "final_concept_id": final_concept_id,
            "content": to_json(content),
            "version": 1,
            "docx_path": docx_path,
            "created_at": now,
            "updated_at": now,
        }
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO proposals (
                    id, project_id, final_concept_id, content, version, docx_path, created_at, updated_at
                ) VALUES (
                    :id, :project_id, :final_concept_id, :content, :version, :docx_path, :created_at, :updated_at
                )
                """,
                row,
            )
        return self.get_by_project(project_id)

    def get_by_project(self, project_id: str) -> dict | None:
        with get_connection() as connection:
            row = connection.execute(
                "SELECT * FROM proposals WHERE project_id = ?",
                (project_id,),
            ).fetchone()
        return self._deserialize(row) if row else None

    def create_export(self, project_id: str, proposal_id: str, file_path: str) -> dict:
        row = {
            "id": new_id("exp"),
            "project_id": project_id,
            "proposal_id": proposal_id,
            "file_path": file_path,
            "created_at": utc_now(),
        }
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO exports (id, project_id, proposal_id, file_path, created_at)
                VALUES (:id, :project_id, :proposal_id, :file_path, :created_at)
                """,
                row,
            )
        return row

    def get_export(self, export_id: str) -> dict | None:
        with get_connection() as connection:
            return connection.execute(
                "SELECT * FROM exports WHERE id = ?",
                (export_id,),
            ).fetchone()

    @staticmethod
    def _deserialize(row: dict) -> dict:
        row["content"] = from_json(row.get("content"), {})
        return row

