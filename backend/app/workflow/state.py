from __future__ import annotations

from typing import TypedDict


class ProductWorkflowState(TypedDict, total=False):
    project_id: str
    run_id: str
    project_context: dict
    files: list[dict]
    evidence_units: list[dict]
    opportunities: list[dict]
    selected_opportunities: list[dict]
    concepts: list[dict]
    current_round: int
    user_evaluations: list[dict]
    red_team_evaluations: list[dict]
    feasibility_evaluations: list[dict]
    concept_scores: list[dict]
    concepts_to_revise: list[str]
    rejected_concept_ids: list[str]
    final_concept: dict
    final_decision: dict
    proposal: dict
    current_step: str
    progress: int
    errors: list[dict]
