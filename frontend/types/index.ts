export type ProjectStatus = "draft" | "ready" | "running" | "completed" | "failed";
export type ParseStatus = "pending" | "completed" | "failed";
export type WorkflowStatus = "pending" | "running" | "completed" | "failed";

export interface Project {
  id: string;
  name: string;
  category: string;
  scenario: string;
  target_market: string;
  target_users: string[];
  price_min: number | null;
  price_max: number | null;
  exploration_goal: string;
  constraints: string[];
  status: ProjectStatus;
  created_at: string;
  updated_at: string;
}

export interface SourceFile {
  id: string;
  project_id: string;
  filename: string;
  file_type: string;
  source_type: string;
  file_path: string;
  mime_type?: string | null;
  parse_status: ParseStatus;
  parse_error?: string | null;
  parsed_text_path?: string | null;
  created_at: string;
}

export interface EvidenceUnit {
  id: string;
  original_text: string;
  summary: string;
  evidence_type: string;
  user_type?: string | null;
  scenario?: string | null;
  product_name?: string | null;
  quality_level: "high" | "medium" | "low";
  source_location: string;
  metadata: Record<string, unknown>;
  created_at?: string;
}

export interface EvidenceListResponse {
  items: EvidenceUnit[];
  total: number;
}

export interface ProductOpportunity {
  id?: string;
  title: string;
  target_user: string;
  scenario: string;
  user_job: string;
  current_problem: string;
  existing_solution_gap: string;
  potential_value: string;
  supporting_evidence_ids: string[];
  uncertainty_items: string[];
  score_detail: Record<string, number>;
  rank_order: number;
  selected: boolean;
  created_at?: string;
}

export interface OpportunityListResponse {
  items: ProductOpportunity[];
  total: number;
}

export interface ProductConcept {
  id?: string;
  name: string;
  source_opportunity_id: string;
  target_user: string;
  target_scenario: string;
  positioning: string;
  core_value: string;
  product_form: string;
  key_features: string[];
  differentiation: string[];
  assumptions: string[];
  risks: string[];
  version: number;
  status: string;
  revision_reason?: string | null;
  round_number: number;
  created_at?: string;
}

export interface ConceptListResponse {
  items: ProductConcept[];
  total: number;
}

export interface EvaluationRead {
  id: string;
  project_id: string;
  concept_id: string;
  evaluator_type: "user" | "red_team" | "feasibility";
  evaluator_name: string;
  round_number: number;
  result: Record<string, unknown>;
  score?: number | null;
  created_at: string;
}

export interface EvaluationListResponse {
  items: EvaluationRead[];
  total: number;
}

export interface WorkflowRun {
  id: string;
  project_id: string;
  current_step: string;
  progress: number;
  status: WorkflowStatus;
  error?: string | null;
  summary?: string | null;
  created_at: string;
  updated_at: string;
}

export interface WorkflowEvent {
  run_id: string;
  step: string;
  step_name: string;
  progress: number;
  message: string;
  payload: Record<string, unknown>;
}

export interface WorkflowStartResponse {
  run_id: string;
  status: WorkflowStatus;
}

export interface ProposalRead {
  id: string;
  project_id: string;
  final_concept_id?: string | null;
  content: Record<string, unknown>;
  version: number;
  docx_path?: string | null;
  created_at: string;
  updated_at: string;
}

export interface ExportRead {
  id: string;
  project_id: string;
  proposal_id: string;
  file_path: string;
  download_url: string;
  created_at: string;
}

export interface FileParseResponse {
  project_id: string;
  parsed_file_count: number;
  evidence_count: number;
}
