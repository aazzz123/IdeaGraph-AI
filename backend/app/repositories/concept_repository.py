from __future__ import annotations

from app.core.database import get_connection
from app.utils import from_json, new_id, to_json, utc_now


class ConceptRepository:
    def create_many(self, project_id: str, items: list[dict]) -> list[dict]:
        now = utc_now()
        rows = []
        with get_connection() as connection:
            for item in items:
                row = {
                    "id": item.get("id") or new_id("cpt"),
                    "project_id": project_id,
                    "source_opportunity_id": item["source_opportunity_id"],
                    "version": item.get("version", 1),
                    "name": item["name"],
                    "target_user": item["target_user"],
                    "target_scenario": item["target_scenario"],
                    "positioning": item["positioning"],
                    "core_value": item["core_value"],
                    "product_form": item["product_form"],
                    "key_features": to_json(item["key_features"]),
                    "differentiation": to_json(item["differentiation"]),
                    "assumptions": to_json(item["assumptions"]),
                    "risks": to_json(item["risks"]),
                    "status": item["status"],
                    "revision_reason": item.get("revision_reason"),
                    "round_number": item.get("round_number", 1),
                    "created_at": now,
                }
                rows.append(row)
            connection.executemany(
                """
                INSERT INTO concepts (
                    id, project_id, source_opportunity_id, version, name, target_user,
                    target_scenario, positioning, core_value, product_form, key_features,
                    differentiation, assumptions, risks, status, revision_reason,
                    round_number, created_at
                ) VALUES (
                    :id, :project_id, :source_opportunity_id, :version, :name, :target_user,
                    :target_scenario, :positioning, :core_value, :product_form, :key_features,
                    :differentiation, :assumptions, :risks, :status, :revision_reason,
                    :round_number, :created_at
                )
                """,
                rows,
            )
        return [self._deserialize(row) for row in rows]

    def list_by_project(self, project_id: str) -> list[dict]:
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT * FROM concepts
                WHERE project_id = ?
                ORDER BY round_number ASC, version ASC, created_at ASC
                """,
                (project_id,),
            ).fetchall()
        return [self._deserialize(row) for row in rows]

    def get(self, concept_id: str) -> dict | None:
        with get_connection() as connection:
            row = connection.execute("SELECT * FROM concepts WHERE id = ?", (concept_id,)).fetchone()
        return self._deserialize(row) if row else None

    def update_status(self, concept_id: str, status: str) -> None:
        with get_connection() as connection:
            connection.execute("UPDATE concepts SET status = ? WHERE id = ?", (status, concept_id))

    @staticmethod
    def _deserialize(row: dict) -> dict:
        row["key_features"] = from_json(row.get("key_features"), [])
        row["differentiation"] = from_json(row.get("differentiation"), [])
        row["assumptions"] = from_json(row.get("assumptions"), [])
        row["risks"] = from_json(row.get("risks"), [])
        return row

