from __future__ import annotations

from app.dependencies import scoring_service


def calculate_concept_score(user_score: float, red_team_penalty: float, feasibility_score: float) -> float:
    return scoring_service.score_concept(user_score, red_team_penalty, feasibility_score)

