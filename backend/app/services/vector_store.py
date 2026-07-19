from __future__ import annotations

from collections import Counter


class VectorStoreService:
    def __init__(self) -> None:
        self._memory: dict[str, dict[str, Counter]] = {}

    def index(self, project_id: str, evidence_items: list[dict]) -> None:
        self._memory.setdefault(project_id, {})
        for item in evidence_items:
            self._memory[project_id][item["id"]] = Counter(item["summary"].split())

    def query(self, project_id: str, query_text: str, limit: int = 5) -> list[str]:
        query_counter = Counter(query_text.split())
        scores: list[tuple[str, int]] = []
        for evidence_id, vector in self._memory.get(project_id, {}).items():
            score = sum(min(vector[token], count) for token, count in query_counter.items())
            scores.append((evidence_id, score))
        return [evidence_id for evidence_id, score in sorted(scores, key=lambda item: item[1], reverse=True)[:limit] if score > 0]

