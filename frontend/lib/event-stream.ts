import type { WorkflowEvent } from "@/types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000/api/v1";

export function subscribeWorkflowEvents(
  runId: string,
  handlers: {
    onMessage: (event: WorkflowEvent) => void;
    onError?: () => void;
  },
) {
  const source = new EventSource(`${API_BASE}/workflow-runs/${runId}/events`);
  source.onmessage = (event) => {
    try {
      handlers.onMessage(JSON.parse(event.data) as WorkflowEvent);
    } catch {
      handlers.onError?.();
    }
  };
  source.onerror = () => {
    handlers.onError?.();
  };
  return () => source.close();
}
