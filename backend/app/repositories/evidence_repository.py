from __future__ import annotations

from app.core.database import get_connection
from app.utils import from_json, new_id, to_json, utc_now


class EvidenceRepository:
    def create_many(self, project_id: str, source_file_id: str, items: list[dict]) -> list[dict]:
        now = utc_now()
        rows = []
        for item in items:
            row = {
                "id": item.get("id") or new_id("evd"),
                "project_id": project_id,
                "source_file_id": source_file_id,
                "original_text": item["original_text"],
                "summary": item["summary"],
                "evidence_type": item["evidence_type"],
                "user_type": item.get("user_type"),
                "scenario": item.get("scenario"),
                "product_name": item.get("product_name"),
                "quality_level": item["quality_level"],
                "source_location": item["source_location"],
                "metadata": to_json(item.get("metadata", {})),
                "created_at": now,
            }
            rows.append(row)
        with get_connection() as connection:
            connection.executemany(
                """
                INSERT INTO evidence_units (
                    id, project_id, source_file_id, original_text, summary, evidence_type,
                    user_type, scenario, product_name, quality_level, source_location,
                    metadata, created_at
                ) VALUES (
                    :id, :project_id, :source_file_id, :original_text, :summary, :evidence_type,
                    :user_type, :scenario, :product_name, :quality_level, :source_location,
                    :metadata, :created_at
                )
                """,
                rows,
            )
        return [self._deserialize(row) for row in rows]

    def list_by_project(self, project_id: str) -> list[dict]:
        with get_connection() as connection:
            rows = connection.execute(
                "SELECT * FROM evidence_units WHERE project_id = ? ORDER BY created_at ASC",
                (project_id,),
            ).fetchall()
        return [self._deserialize(row) for row in rows]

    @staticmethod
    def _deserialize(row: dict) -> dict:
        row["metadata"] = from_json(row.get("metadata"), {})
        return row

