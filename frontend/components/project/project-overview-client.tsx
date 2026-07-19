"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { ArrowRight, Files, PlayCircle, Sparkle, SpinnerGap } from "@phosphor-icons/react";

import { Button } from "@/components/ui/button";
import { Panel } from "@/components/ui/panel";
import { Skeleton } from "@/components/ui/skeleton";
import { ProjectShell } from "@/components/layout/project-shell";
import { ProjectSummary } from "@/components/project/project-summary";
import { FileUploader } from "@/components/upload/file-uploader";
import { UploadedFileList } from "@/components/upload/uploaded-file-list";
import { WorkflowProgress } from "@/components/workflow/workflow-progress";
import { apiClient } from "@/lib/api-client";
import { useProject } from "@/hooks/use-project";
import { useWorkflowRun } from "@/hooks/use-workflow-run";

export function ProjectOverviewClient({
  projectId,
  initialRunId = null,
}: {
  projectId: string;
  initialRunId?: string | null;
}) {
  const { project, files, loading, error, refreshFiles } = useProject(projectId);
  const [runId, setRunId] = useState<string | null>(initialRunId);
  const [parsing, setParsing] = useState(false);
  const [starting, setStarting] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);
  const { run, events } = useWorkflowRun(runId);

  const stats = useMemo(
    () => ({
      files: files.length,
      parsed: files.filter((file) => file.parse_status === "completed").length,
      failed: files.filter((file) => file.parse_status === "failed").length,
    }),
    [files],
  );

  async function handleStart() {
    if (!project) return;
    setActionError(null);
    setParsing(true);
    try {
      await apiClient.parseFiles(project.id);
      await refreshFiles();
      setParsing(false);
      setStarting(true);
      const started = await apiClient.startWorkflow(project.id);
      setRunId(started.run_id);
    } catch (err) {
      setActionError(err instanceof Error ? err.message : "启动失败");
    } finally {
      setParsing(false);
      setStarting(false);
    }
  }

  if (loading) {
    return (
      <div className="page-frame space-y-6">
        <Skeleton className="h-[160px]" />
        <div className="grid gap-6 lg:grid-cols-[minmax(0,1.15fr)_420px]">
          <Skeleton className="h-[420px]" />
          <Skeleton className="h-[420px]" />
        </div>
      </div>
    );
  }

  if (!project || error) {
    return (
      <div className="page-frame">
        <Panel className="text-sm text-rose-600">{error || "项目不存在"}</Panel>
      </div>
    );
  }

  return (
    <ProjectShell project={project} activePath={`/projects/${project.id}`}>
      <div className="grid gap-6 lg:grid-cols-[minmax(0,1.15fr)_420px]">
        <div className="space-y-6">
          <ProjectSummary project={project} />
          <Panel className="space-y-5">
            <div className="flex items-center justify-between gap-3">
              <div>
                <span className="section-label">输入资料</span>
                <h2 className="mt-3 text-2xl font-medium tracking-[-0.04em] text-[var(--text)]">上传、解析、再启动</h2>
              </div>
              <div className="accent-chip">
                <Files size={16} />
                {stats.parsed}/{stats.files} 已解析
              </div>
            </div>
            <FileUploader projectId={project.id} onUploaded={refreshFiles} />
            <UploadedFileList files={files} />
            <div className="flex flex-wrap gap-3">
              <Button onClick={handleStart} disabled={files.length === 0 || parsing || starting}>
                {parsing || starting ? <SpinnerGap size={18} className="animate-spin" /> : <PlayCircle size={18} />}
                {parsing ? "正在解析" : starting ? "正在启动" : "重新解析并启动工作流"}
              </Button>
              <Link href={`/projects/${project.id}/insights`}>
                <Button variant="secondary">
                  查看机会洞察
                  <ArrowRight size={18} />
                </Button>
              </Link>
            </div>
            {actionError ? <p className="text-sm text-rose-600">{actionError}</p> : null}
          </Panel>
        </div>
        <div className="space-y-6">
          <Panel className="space-y-4">
            <div>
              <span className="section-label">状态摘要</span>
              <h2 className="mt-3 text-2xl font-medium tracking-[-0.04em] text-[var(--text)]">系统准备度</h2>
            </div>
            <div className="grid gap-3">
              <div className="metric-tile">
                <p className="text-xs text-[var(--text-soft)]">资料总数</p>
                <p className="metric-value mt-2 text-[var(--text)]">{stats.files}</p>
              </div>
              <div className="metric-tile">
                <p className="text-xs text-[var(--text-soft)]">解析完成</p>
                <p className="metric-value mt-2 text-[var(--accent)]">{stats.parsed}</p>
              </div>
              <div className="metric-tile">
                <p className="text-xs text-[var(--text-soft)]">失败文件</p>
                <p className="metric-value mt-2 text-rose-600">{stats.failed}</p>
              </div>
            </div>
          </Panel>
          <Panel>
            <WorkflowProgress run={run} events={events} />
          </Panel>
        </div>
      </div>
    </ProjectShell>
  );
}
