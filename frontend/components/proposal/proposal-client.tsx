"use client";

import { useEffect, useMemo, useState } from "react";
import { DownloadSimple, GitBranch, Scales, SpinnerGap } from "@phosphor-icons/react";

import { ProjectShell } from "@/components/layout/project-shell";
import { Button } from "@/components/ui/button";
import { Panel } from "@/components/ui/panel";
import { Skeleton } from "@/components/ui/skeleton";
import { apiClient } from "@/lib/api-client";
import { useProject } from "@/hooks/use-project";
import type { ExportRead, ProductConcept, ProposalRead } from "@/types";

type ProposalContent = {
  background?: Record<string, string>;
  target_users?: string[];
  opportunities?: Array<Record<string, unknown>>;
  concepts?: ProductConcept[];
  final_concept?: ProductConcept | null;
  decision_path?: Record<string, string | null>;
  final_concept_evaluations?: Array<Record<string, unknown>>;
};

export function ProposalClient({ projectId }: { projectId: string }) {
  const { project, loading: projectLoading, error: projectError } = useProject(projectId);
  const [proposal, setProposal] = useState<ProposalRead | null>(null);
  const [concepts, setConcepts] = useState<ProductConcept[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [exporting, setExporting] = useState(false);
  const [exportInfo, setExportInfo] = useState<ExportRead | null>(null);

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      try {
        const conceptData = await apiClient.getConcepts(projectId);
        let proposalData: ProposalRead | null = null;
        try {
          proposalData = await apiClient.getProposal(projectId);
        } catch (proposalError) {
          const message = proposalError instanceof Error ? proposalError.message : "";
          if (!message.includes("not found")) {
            throw proposalError;
          }
        }
        if (!active) return;
        setProposal(proposalData);
        setConcepts(conceptData.items);
      } catch (err) {
        if (!active) return;
        setError(err instanceof Error ? err.message : "提案读取失败");
      } finally {
        if (active) setLoading(false);
      }
    }
    void load();
    return () => {
      active = false;
    };
  }, [projectId]);

  const content = (proposal?.content ?? {}) as ProposalContent;
  const finalConcept = (content.final_concept as ProductConcept | undefined) ?? null;
  const decisionPath = content.decision_path ?? {};

  const comparison = useMemo(
    () =>
      concepts.map((concept) => ({
        id: concept.id,
        name: concept.name,
        version: concept.version,
        value: concept.core_value,
        riskCount: concept.risks.length,
        featureCount: concept.key_features.length,
      })),
    [concepts],
  );

  async function handleExport() {
    if (!project) return;
    setExporting(true);
    try {
      const exportData = await apiClient.exportDocx(project.id);
      setExportInfo(exportData);
      window.open(apiClient.getDownloadUrl(exportData.download_url), "_blank", "noopener,noreferrer");
    } catch (err) {
      setError(err instanceof Error ? err.message : "导出失败");
    } finally {
      setExporting(false);
    }
  }

  if (projectLoading || loading) {
    return (
      <div className="page-frame space-y-6">
        <Skeleton className="h-[160px]" />
        <Skeleton className="h-[700px]" />
      </div>
    );
  }

  if (!project || projectError || error) {
    return (
      <div className="page-frame">
        <Panel className="text-sm text-rose-600">{projectError || error || "项目不存在"}</Panel>
      </div>
    );
  }

  return (
    <ProjectShell project={project} activePath={`/projects/${project.id}/proposal`}>
      <div className="space-y-6">
        <Panel strong className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_300px]">
          <div className="space-y-4">
            <span className="section-label">最终提案</span>
            <h2 className="text-4xl font-medium tracking-[-0.05em] text-[var(--text)]">
              {finalConcept?.name || "尚未收敛出最终概念"}
            </h2>
            <p className="hero-kicker">
              页面集中展示最终概念、关键洞察、候选方案比较、收敛原因与导出动作，适合比赛演示时快速切换讲述路径。
            </p>
          </div>
          <div className="flex flex-col justify-between gap-4">
            <div className="metric-tile">
              <p className="text-xs text-[var(--text-soft)]">提案版本</p>
              <p className="metric-value mt-2 text-[var(--text)]">{proposal?.version ?? 0}</p>
            </div>
            <Button onClick={handleExport} disabled={exporting || !proposal} className="w-full">
              {exporting ? <SpinnerGap size={18} className="animate-spin" /> : <DownloadSimple size={18} />}
              {exporting ? "正在导出 Word" : "导出 Word 提案"}
            </Button>
            {exportInfo ? <p className="text-xs text-[var(--text-soft)]">已生成导出文件：{exportInfo.id}</p> : null}
          </div>
        </Panel>

        <div className="grid gap-6 lg:grid-cols-[minmax(0,1.1fr)_420px]">
          <div className="space-y-6">
            <Panel className="space-y-5">
              <div>
                <span className="section-label">最终概念</span>
                <h3 className="mt-3 text-2xl font-medium tracking-[-0.04em] text-[var(--text)]">定位与价值主张</h3>
              </div>
              {finalConcept ? (
                <>
                  <div className="rounded-[20px] border border-[var(--line)] bg-white/78 p-5">
                    <p className="text-xs text-[var(--text-soft)]">定位</p>
                    <p className="mt-3 text-sm leading-8 text-[var(--text)]">{finalConcept.positioning}</p>
                  </div>
                  <div className="rounded-[20px] border border-[var(--line)] bg-white/78 p-5">
                    <p className="text-xs text-[var(--text-soft)]">核心价值</p>
                    <p className="mt-3 text-sm leading-8 text-[var(--text)]">{finalConcept.core_value}</p>
                  </div>
                  <div className="grid gap-4 md:grid-cols-2">
                    <div className="metric-tile">
                      <p className="mb-3 text-xs text-[var(--text-soft)]">关键功能</p>
                      <div className="space-y-2">
                        {finalConcept.key_features.map((feature) => (
                          <p key={feature} className="text-sm leading-7 text-[var(--text)]">
                            {feature}
                          </p>
                        ))}
                      </div>
                    </div>
                    <div className="metric-tile">
                      <p className="mb-3 text-xs text-[var(--text-soft)]">风险与未知</p>
                      <div className="space-y-2">
                        {finalConcept.risks.map((risk) => (
                          <p key={risk} className="text-sm leading-7 text-[var(--text)]">
                            {risk}
                          </p>
                        ))}
                      </div>
                    </div>
                  </div>
                </>
              ) : (
                <div className="rounded-[20px] border border-dashed border-[var(--line)] bg-white/58 px-4 py-6 text-sm text-[var(--text-soft)]">
                  当前提案还没有最终概念，可能是工作流尚未完成或所有概念被淘汰。
                </div>
              )}
            </Panel>

            <Panel className="space-y-4">
              <div className="flex items-center gap-2 text-sm text-[var(--text-soft)]">
                <Scales size={18} />
                候选概念比较
              </div>
              <div className="overflow-x-auto">
                <table className="min-w-full text-left text-sm">
                  <thead>
                    <tr className="border-b border-[var(--line)] text-[var(--text-soft)]">
                      <th className="px-3 py-3 font-normal">概念</th>
                      <th className="px-3 py-3 font-normal">版本</th>
                      <th className="px-3 py-3 font-normal">功能数</th>
                      <th className="px-3 py-3 font-normal">风险数</th>
                    </tr>
                  </thead>
                  <tbody>
                    {comparison.map((item) => (
                      <tr key={item.id} className="border-b border-[var(--line)]/70 last:border-0">
                        <td className="px-3 py-4 text-[var(--text)]">{item.name}</td>
                        <td className="px-3 py-4 text-[var(--text-soft)]">{item.version}</td>
                        <td className="px-3 py-4 text-[var(--text-soft)]">{item.featureCount}</td>
                        <td className="px-3 py-4 text-[var(--text-soft)]">{item.riskCount}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Panel>
          </div>

          <div className="space-y-6">
            <Panel className="space-y-4">
              <div className="flex items-center gap-2 text-sm text-[var(--text-soft)]">
                <GitBranch size={18} />
                决策路径
              </div>
              <div className="rounded-[20px] border border-[var(--line)] bg-white/78 p-5">
                <p className="text-xs text-[var(--text-soft)]">系统选择理由</p>
                <p className="mt-3 text-sm leading-8 text-[var(--text)]">{decisionPath.reason ?? "暂无"}</p>
              </div>
            </Panel>
            <Panel className="space-y-4">
              <div>
                <span className="section-label">背景信息</span>
                <h3 className="mt-3 text-2xl font-medium tracking-[-0.04em] text-[var(--text)]">提案上下文</h3>
              </div>
              <div className="space-y-3">
                {Object.entries(content.background ?? {}).map(([key, value]) => (
                  <div key={key} className="rounded-[20px] border border-[var(--line)] bg-white/78 px-4 py-4">
                    <p className="text-xs text-[var(--text-soft)]">{key}</p>
                    <p className="mt-2 text-sm leading-7 text-[var(--text)]">{value}</p>
                  </div>
                ))}
              </div>
            </Panel>
          </div>
        </div>
      </div>
    </ProjectShell>
  );
}
