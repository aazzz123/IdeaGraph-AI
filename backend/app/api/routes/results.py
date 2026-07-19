from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.dependencies import (
    concept_repository,
    evaluation_repository,
    evidence_repository,
    opportunity_repository,
    project_repository,
    proposal_repository,
)
from app.schemas.concept import ConceptListResponse, ProductConcept
from app.schemas.evaluation import EvaluationListResponse, EvaluationRead
from app.schemas.evidence import EvidenceListResponse, EvidenceUnit
from app.schemas.opportunity import OpportunityListResponse, ProductOpportunity
from app.schemas.proposal import ProposalRead

router = APIRouter()


def _ensure_project(project_id: str) -> None:
    if not project_repository.get(project_id):
        raise HTTPException(status_code=404, detail="Project not found")


@router.get("/projects/{project_id}/evidence", response_model=EvidenceListResponse)
def list_evidence(project_id: str) -> EvidenceListResponse:
    _ensure_project(project_id)
    items = evidence_repository.list_by_project(project_id)
    return EvidenceListResponse(items=[EvidenceUnit.model_validate(item) for item in items], total=len(items))


@router.get("/projects/{project_id}/opportunities", response_model=OpportunityListResponse)
def list_opportunities(project_id: str) -> OpportunityListResponse:
    _ensure_project(project_id)
    items = opportunity_repository.list_by_project(project_id)
    return OpportunityListResponse(items=[ProductOpportunity.model_validate(item) for item in items], total=len(items))


@router.get("/projects/{project_id}/concepts", response_model=ConceptListResponse)
def list_concepts(project_id: str) -> ConceptListResponse:
    _ensure_project(project_id)
    items = concept_repository.list_by_project(project_id)
    return ConceptListResponse(items=[ProductConcept.model_validate(item) for item in items], total=len(items))


@router.get("/concepts/{concept_id}/evaluations", response_model=EvaluationListResponse)
def list_concept_evaluations(concept_id: str) -> EvaluationListResponse:
    items = evaluation_repository.list_by_concept(concept_id)
    if not items:
        raise HTTPException(status_code=404, detail="Concept evaluations not found")
    return EvaluationListResponse(items=[EvaluationRead.model_validate(item) for item in items], total=len(items))


@router.get("/projects/{project_id}/proposal", response_model=ProposalRead)
def get_proposal(project_id: str) -> ProposalRead:
    _ensure_project(project_id)
    proposal = proposal_repository.get_by_project(project_id)
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposal not found")
    return ProposalRead.model_validate(proposal)
