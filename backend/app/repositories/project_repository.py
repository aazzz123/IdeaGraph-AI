from __future__ import annotations

from app.core.database import get_connection
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.utils import from_json, new_id, to_json, utc_now


class ProjectRepository:
    def create(self, payload: ProjectCreate) -> dict:
        project_id = new_id("proj")
        now = utc_now()
        row = {
            "id": project_id,
            "name": payload.name,
            "category": payload.category,
            "scenario": payload.scenario,
            "target_market": payload.target_market,
            "target_users": to_json(payload.target_users),
            "price_min": payload.price_min,
            "price_max": payload.price_max,
            "exploration_goal": payload.exploration_goal,
            "constraints": to_json(payload.constraints),
            "status": "draft",
            "created_at": now,
            "updated_at": now,
        }
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO projects (
                    id, name, category, scenario, target_market, target_users,
                    price_min, price_max, exploration_goal, constraints, status,
                    created_at, updated_at
                ) VALUES (
                    :id, :name, :category, :scenario, :target_market, :target_users,
                    :price_min, :price_max, :exploration_goal, :constraints, :status,
                    :created_at, :updated_at
                )
                """,
                row,
            )
        return self.get(project_id)

    def get(self, project_id: str) -> dict | None:
        with get_connection() as connection:
            row = connection.execute(
                "SELECT * FROM projects WHERE id = ?",
                (project_id,),
            ).fetchone()
        return self._deserialize(row)

    def list(self) -> list[dict]:
        with get_connection() as connection:
            rows = connection.execute(
                "SELECT * FROM projects ORDER BY created_at DESC"
            ).fetchall()
        return [self._deserialize(row) for row in rows]

    def update(self, project_id: str, payload: ProjectUpdate | dict) -> dict | None:
        project = self.get(project_id)
        if not project:
            return None
        data = payload.model_dump(exclude_none=True) if isinstance(payload, ProjectUpdate) else dict(payload)
        if not data:
            return project
        for field in ("target_users", "constraints"):
            if field in data:
                data[field] = to_json(data[field])
        data["updated_at"] = utc_now()
        assignments = ", ".join(f"{key} = :{key}" for key in data)
        data["id"] = project_id
        with get_connection() as connection:
            connection.execute(
                f"UPDATE projects SET {assignments} WHERE id = :id",
                data,
            )
        return self.get(project_id)

    @staticmethod
    def _deserialize(row: dict | None) -> dict | None:
        if not row:
            return None
        row["target_users"] = from_json(row.get("target_users"), [])
        row["constraints"] = from_json(row.get("constraints"), [])
        return row
