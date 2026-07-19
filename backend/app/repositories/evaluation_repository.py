from __future__ import annotations

from app.core.database import get_connection
from app.utils import from_json, new_id, to_json, utc_now


class EvaluationRepository:
    def create_many(self, project_id: str, concept_id: str, evaluator_type: str, items: list[dict]) -> list[dict]:
        now = utc_now()
        rows = []
        with get_connection() as connection:
            for item in items:
                row = {
                    "id": new_id("eval"),
                    "project_id": project_id,
                    "concept_id": concept_id,
                    "evaluator_type": evaluator_type,
                    "evaluator_name": item["evaluator_name"],
                    "round_number": item["round_number"],
                    "result": to_json(item["result"]),
                    "score": item.get("score"),
                    "created_at": now,
                }
                rows.append(row)
            connection.executemany(
                """
                INSERT INTO evaluations (
                    id, project_id, concept_id, evaluator_type, evaluator_name,
                    round_number, result, score, created_at
                ) VALUES (
                    :id, :project_id, :concept_id, :evaluator_type, :evaluator_name,
                    :round_number, :result, :score, :created_at
                )
                """,
                rows,
            )
        return [self._deserialize(row) for row in rows]

    def list_by_project(self, project_id: str) -> list[dict]:
        with get_connection() as connection:
            rows = connection.execute(
                "SELECT * FROM evaluations WHERE project_id = ? ORDER BY created_at ASC",
                (project_id,),
            ).fetchall()
        return [self._deserialize(row) for row in rows]

    def list_by_concept(self, concept_id: str) -> list[dict]:
        with get_connection() as connection:
            rows = connection.execute(
                "SELECT * FROM evaluations WHERE concept_id = ? ORDER BY created_at ASC",
                (concept_id,),
            ).fetchall()
        return [self._deserialize(row) for row in rows]

    @staticmethod
    def _deserialize(row: dict) -> dict:
        row["result"] = from_json(row.get("result"), {})
        return row

