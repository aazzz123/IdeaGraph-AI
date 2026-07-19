from __future__ import annotations

from app.core.database import get_connection
from app.utils import from_json, new_id, to_json, utc_now


class OpportunityRepository:
    def replace_for_project(self, project_id: str, items: list[dict]) -> list[dict]:
        with get_connection() as connection:
            connection.execute("DELETE FROM opportunities WHERE project_id = ?", (project_id,))
            rows = []
            now = utc_now()
            for index, item in enumerate(items, start=1):
                row = {
                    "id": item.get("id") or new_id("opp"),
                    "project_id": project_id,
                    "title": item["title"],
                    "target_user": item["target_user"],
                    "scenario": item["scenario"],
                    "user_job": item["user_job"],
                    "current_problem": item["current_problem"],
                    "existing_solution_gap": item["existing_solution_gap"],
                    "potential_value": item["potential_value"],
                    "supporting_evidence_ids": to_json(item["supporting_evidence_ids"]),
                    "uncertainty_items": to_json(item["uncertainty_items"]),
                    "score_detail": to_json(item["score_detail"]),
                    "rank_order": item.get("rank_order", index),
                    "selected": 1 if item.get("selected") else 0,
                    "created_at": now,
                }
                rows.append(row)
            connection.executemany(
                """
                INSERT INTO opportunities (
                    id, project_id, title, target_user, scenario, user_job, current_problem,
                    existing_solution_gap, potential_value, supporting_evidence_ids,
                    uncertainty_items, score_detail, rank_order, selected, created_at
                ) VALUES (
                    :id, :project_id, :title, :target_user, :scenario, :user_job, :current_problem,
                    :existing_solution_gap, :potential_value, :supporting_evidence_ids,
                    :uncertainty_items, :score_detail, :rank_order, :selected, :created_at
                )
                """,
                rows,
            )
        return self.list_by_project(project_id)

    def list_by_project(self, project_id: str) -> list[dict]:
        with get_connection() as connection:
            rows = connection.execute(
                "SELECT * FROM opportunities WHERE project_id = ? ORDER BY rank_order ASC",
                (project_id,),
            ).fetchall()
        return [self._deserialize(row) for row in rows]

    @staticmethod
    def _deserialize(row: dict) -> dict:
        row["supporting_evidence_ids"] = from_json(row.get("supporting_evidence_ids"), [])
        row["uncertainty_items"] = from_json(row.get("uncertainty_items"), [])
        row["score_detail"] = from_json(row.get("score_detail"), {})
        row["selected"] = bool(row.get("selected"))
        return row

