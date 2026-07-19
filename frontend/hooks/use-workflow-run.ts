"use client";

import { useEffect, useState } from "react";

import { apiClient } from "@/lib/api-client";
import { subscribeWorkflowEvents } from "@/lib/event-stream";
import type { WorkflowEvent, WorkflowRun } from "@/types";

export function useWorkflowRun(runId?: string | null) {
  const [run, setRun] = useState<WorkflowRun | null>(null);
  const [events, setEvents] = useState<WorkflowEvent[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!runId) return;
    let active = true;
    void apiClient
      .getWorkflowRun(runId)
      .then((data) => {
        if (active) setRun(data);
      })
      .catch((err: Error) => {
        if (active) setError(err.message);
      });

    const unsubscribe = subscribeWorkflowEvents(runId, {
      onMessage: (event) => {
        if (!active) return;
        setEvents((prev) => [...prev, event]);
        setRun((prev) =>
          prev
            ? {
                ...prev,
                current_step: event.step,
                progress: event.progress,
                status: event.step === "failed" ? "failed" : event.step === "completed" ? "completed" : "running",
                updated_at: new Date().toISOString(),
              }
            : null,
        );
      },
      onError: () => {
        if (active) setError("进度流连接中断");
      },
    });

    return () => {
      active = false;
      unsubscribe();
    };
  }, [runId]);

  return { run, events, error };
}
