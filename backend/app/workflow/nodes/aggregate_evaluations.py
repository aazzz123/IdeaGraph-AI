from __future__ import annotations

from collections import defaultdict

from app.workflow.scoring import calculate_concept_score
from app.workflow.state import ProductWorkflowState


async def aggregate_evaluations(state: ProductWorkflowState) -> ProductWorkflowState:
    user_scores: dict[str, list[float]] = defaultdict(list)
    red_scores: dict[str, list[float]] = defaultdict(list)
    feasibility_scores: dict[str, list[float]] = defaultdict(list)

    for item in state.get("user_evaluations", []):
        user_scores[item["concept_id"]].append(item["score"] or 0.0)
    for item in state.get("red_team_evaluations", []):
        red_scores[item["concept_id"]].append(item["score"] or 0.0)
    for item in state.get("feasibility_evaluations", []):
        feasibility_scores[item["concept_id"]].append(item["score"] or 0.0)

    concept_scores = []
    concepts_to_revise = []
    rejected_concept_ids = []

    for concept in state.get("concepts", []):
        concept_id = concept["id"]
        user_score = sum(user_scores[concept_id]) / max(1, len(user_scores[concept_id]))
        red_penalty = 5 - (sum(red_scores[concept_id]) / max(1, len(red_scores[concept_id])))
        feasibility_score = sum(feasibility_scores[concept_id]) / max(1, len(feasibility_scores[concept_id]))
        total = calculate_concept_score(user_score, red_penalty, feasibility_score)
        concept_scores.append(
            {
                "concept_id": concept_id,
                "user_score": round(user_score, 2),
                "red_team_penalty": round(red_penalty, 2),
                "feasibility_score": round(feasibility_score, 2),
                "total_score": total,
            }
        )
        if total < 2.8:
            rejected_concept_ids.append(concept_id)
        elif total < 3.6:
            concepts_to_revise.append(concept_id)

    return {
        **state,
        "concept_scores": sorted(concept_scores, key=lambda item: item["total_score"], reverse=True),
        "concepts_to_revise": concepts_to_revise,
        "rejected_concept_ids": rejected_concept_ids,
    }

