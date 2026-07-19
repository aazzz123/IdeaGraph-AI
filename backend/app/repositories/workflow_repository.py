from __future__ import annotations

from app.core.database import get_connection
from app.utils import new_id, utc_now


class WorkflowRepository:
    def create(self, project_id: str) -> dict:
        now = utc_now()
        row = {
            "id": new_id("run"),
            "project_id": project_id,
            "current_step": "queued",
            "progress": 0,
            "status": "pending",
            "error": None,
            "summary": None,
            "created_at": now,
            "updated_at": now,
        }
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO workflow_runs (
                    id, project_id, current_step, progress, status, error, summary, created_at, updated_at
                ) VALUES (
                    :id, :project_id, :current_step, :progress, :status, :error, :summary, :created_at, :updated_at
                )
                """,
                row,
            )
        return row

    def get(self, run_id: str) -> dict | None:
        with get_connection() as connection:
            return connection.execute(
                "SELECT * FROM workflow_runs WHERE id = ?",
                (run_id,),
            ).fetchone()

    def update(
        self,
        run_id: str,
        *,
        current_step: str | None = None,
        progress: int | None = None,
        status: str | None = None,
        error: str | None = None,
        summary: str | None = None,
    ) -> dict | None:
        data = {"updated_at": utc_now(), "id": run_id}
        if current_step is not None:
            data["current_step"] = current_step
        if progress is not None:
            data["progress"] = progress
        if status is not None:
            data["status"] = status
        if error is not None:
            data["error"] = error
        if summary is not None:
            data["summary"] = summary
        assignments = ", ".join(f"{key} = :{key}" for key in data if key != "id")
        with get_connection() as connection:
            connection.execute(f"UPDATE workflow_runs SET {assignments} WHERE id = :id", data)
        return self.get(run_id)

