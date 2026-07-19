"use client";

import { useEffect, useState } from "react";

import { apiClient } from "@/lib/api-client";
import type { Project, SourceFile } from "@/types";

export function useProject(projectId: string) {
  const [project, setProject] = useState<Project | null>(null);
  const [files, setFiles] = useState<SourceFile[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      setError(null);
      try {
        const [projectData, fileData] = await Promise.all([
          apiClient.getProject(projectId),
          apiClient.listFiles(projectId),
        ]);
        if (!active) return;
        setProject(projectData);
        setFiles(fileData);
      } catch (err) {
        if (!active) return;
        setError(err instanceof Error ? err.message : "项目读取失败");
      } finally {
        if (active) setLoading(false);
      }
    }
    void load();
    return () => {
      active = false;
    };
  }, [projectId]);

  return { project, files, loading, error, refreshFiles: async () => setFiles(await apiClient.listFiles(projectId)) };
}
