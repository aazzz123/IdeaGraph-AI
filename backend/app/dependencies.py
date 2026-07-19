from __future__ import annotations

from app.repositories.concept_repository import ConceptRepository
from app.repositories.evaluation_repository import EvaluationRepository
from app.repositories.evidence_repository import EvidenceRepository
from app.repositories.opportunity_repository import OpportunityRepository
from app.repositories.project_repository import ProjectRepository
from app.repositories.proposal_repository import ProposalRepository
from app.repositories.source_repository import SourceRepository
from app.repositories.workflow_repository import WorkflowRepository
from app.services.docx_exporter import DocxExporterService
from app.services.evidence_extractor import EvidenceExtractorService
from app.services.file_parser import FileParserService
from app.services.llm_client import LLMClient
from app.services.proposal_builder import ProposalBuilderService
from app.services.prompt_service import PromptService
from app.services.retrieval_service import RetrievalService
from app.services.scoring_service import ScoringService
from app.services.text_cleaner import TextCleaner
from app.services.vector_store import VectorStoreService
from app.services.workflow_event_service import WorkflowEventService

project_repository = ProjectRepository()
source_repository = SourceRepository()
evidence_repository = EvidenceRepository()
opportunity_repository = OpportunityRepository()
concept_repository = ConceptRepository()
evaluation_repository = EvaluationRepository()
workflow_repository = WorkflowRepository()
proposal_repository = ProposalRepository()

text_cleaner = TextCleaner()
file_parser = FileParserService()
evidence_extractor = EvidenceExtractorService()
vector_store = VectorStoreService()
retrieval_service = RetrievalService(evidence_repository, vector_store)
scoring_service = ScoringService()
llm_client = LLMClient()
prompt_service = PromptService()
proposal_builder = ProposalBuilderService()
docx_exporter = DocxExporterService()
workflow_event_service = WorkflowEventService()
