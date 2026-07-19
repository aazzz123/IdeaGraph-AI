import type {
  ConceptListResponse,
  EvaluationListResponse,
  ExportRead,
  FileParseResponse,
  OpportunityListResponse,
  Project,
  ProposalRead,
  SourceFile,
  WorkflowRun,
  WorkflowStartResponse,
  EvidenceListResponse,
} from "@/types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000/api/v1";

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      ...(init?.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
      ...init?.headers,
    },
    cache: "no-store",
  });

  if (!response.ok) {
    let message = "请求失败";
    try {
      const data = await response.json();
      message = data.detail ?? message;
    } catch {
      message = response.statusText || message;
    }
    throw new ApiError(message, response.status);
  }

  return response.json() as Promise<T>;
}

export const apiClient = {
  listProjects() {
    return request<Project[]>("/projects");
  },
  createProject(payload: Omit<Project, "id" | "status" | "created_at" | "updated_at">) {
    return request<Project>("/projects", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  getProject(projectId: string) {
    return request<Project>(`/projects/${projectId}`);
  },
  listFiles(projectId: string) {
    return request<SourceFile[]>(`/projects/${projectId}/files`);
  },
  uploadFile(projectId: string, file: File, sourceType: string) {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("source_type", sourceType);
    return request<SourceFile>(`/projects/${projectId}/files`, {
      method: "POST",
      body: formData,
    });
  },
  parseFiles(projectId: string) {
    return request<FileParseResponse>(`/projects/${projectId}/parse`, {
      method: "POST",
    });
  },
  startWorkflow(projectId: string) {
    return request<WorkflowStartResponse>(`/projects/${projectId}/workflow/start`, {
      method: "POST",
    });
  },
  getWorkflowRun(runId: string) {
    return request<WorkflowRun>(`/workflow-runs/${runId}`);
  },
  getEvidence(projectId: string) {
    return request<EvidenceListResponse>(`/projects/${projectId}/evidence`);
  },
  getOpportunities(projectId: string) {
    return request<OpportunityListResponse>(`/projects/${projectId}/opportunities`);
  },
  getConcepts(projectId: string) {
    return request<ConceptListResponse>(`/projects/${projectId}/concepts`);
  },
  getConceptEvaluations(conceptId: string) {
    return request<EvaluationListResponse>(`/concepts/${conceptId}/evaluations`);
  },
  getProposal(projectId: string) {
    return request<ProposalRead>(`/projects/${projectId}/proposal`);
  },
  exportDocx(projectId: string) {
    return request<ExportRead>(`/projects/${projectId}/exports/docx`, {
      method: "POST",
    });
  },
  getDownloadUrl(relativePath: string) {
    return `${API_BASE.replace(/\/api\/v1$/, "")}${relativePath}`;
  },
};
