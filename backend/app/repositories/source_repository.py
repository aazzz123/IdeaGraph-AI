from __future__ import annotations

from app.core.database import get_connection
from app.utils import new_id, utc_now


class SourceRepository:
    def create(
        self,
        project_id: str,
        filename: str,
        file_type: str,
        source_type: str,
        file_path: str,
        mime_type: str | None,
    ) -> dict:
        row = {
            "id": new_id("file"),
            "project_id": project_id,
            "filename": filename,
            "file_type": file_type,
            "source_type": source_type,
            "file_path": file_path,
            "mime_type": mime_type,
            "parse_status": "pending",
            "parse_error": None,
            "parsed_text_path": None,
            "created_at": utc_now(),
        }
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO source_files (
                    id, project_id, filename, file_type, source_type, file_path,
                    mime_type, parse_status, parse_error, parsed_text_path, created_at
                ) VALUES (
                    :id, :project_id, :filename, :file_type, :source_type, :file_path,
                    :mime_type, :parse_status, :parse_error, :parsed_text_path, :created_at
                )
                """,
                row,
            )
        return row

    def list_by_project(self, project_id: str) -> list[dict]:
        with get_connection() as connection:
            return connection.execute(
                "SELECT * FROM source_files WHERE project_id = ? ORDER BY created_at DESC",
                (project_id,),
            ).fetchall()

    def get(self, file_id: str) -> dict | None:
        with get_connection() as connection:
            return connection.execute(
                "SELECT * FROM source_files WHERE id = ?",
                (file_id,),
            ).fetchone()

    def update_parse_result(
        self,
        file_id: str,
        parse_status: str,
        parsed_text_path: str | None = None,
        parse_error: str | None = None,
    ) -> None:
        with get_connection() as connection:
            connection.execute(
                """
                UPDATE source_files
                SET parse_status = ?, parsed_text_path = ?, parse_error = ?
                WHERE id = ?
                """,
                (parse_status, parsed_text_path, parse_error, file_id),
            )

