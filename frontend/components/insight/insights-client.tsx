"use client";

import { useDeferredValue, useEffect, useMemo, useState } from "react";
import { FunnelSimple, MagnifyingGlass, TrendUp } from "@phosphor-icons/react";

import { ProjectShell } from "@/components/layout/project-shell";
import { EvidenceDrawer } from "@/components/insight/evidence-drawer";
import { OpportunityCard } from "@/components/insight/opportunity-card";
import { Panel } from "@/components/ui/panel";
import { Skeleton } from "@/components/ui/skeleton";
import { apiClient } from "@/lib/api-client";
import { useProject } from "@/hooks/use-project";
import type { EvidenceUnit, ProductOpportunity } from "@/types";

export function InsightsClient({ projectId }: { projectId: string }) {
  const { project, loading: projectLoading, error: projectError } = useProject(projectId);
  const [evidence, setEvidence] = useState<EvidenceUnit[]>([]);
  const [opportunities, setOpportunities] = useState<ProductOpportunity[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedEvidence, setSelectedEvidence] = useState<EvidenceUnit | null>(null);
  const [query, setQuery] = useState("");
  const deferredQuery = useDeferredValue(query);

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      try {
        const [evidenceData, opportunityData] = await Promise.all([
          apiClient.getEvidence(projectId),
          apiClient.getOpportunities(projectId),
        ]);
        if (!active) return;
        setEvidence(evidenceData.items);
        setOpportunities(opportunityData.items);
      } catch (err) {
        if (!active) return;
        setError(err instanceof Error ? err.message : "洞察读取失败");
      } finally {
        if (active) setLoading(false);
      }
    }
    void load();
    return () => {
      active = false;
    };
  }, [projectId]);

  const filteredEvidence = useMemo(() => {
    const normalized = deferredQuery.trim().toLowerCase();
    if (!normalized) return evidence;
    return evidence.filter((item) => `${item.summary} ${item.original_text}`.toLowerCase().includes(normalized));
  }, [deferredQuery, evidence]);

  const evidenceMap = useMemo(() => new Map(evidence.map((item) => [item.id, item])), [evidence]);

  if (projectLoading || loading) {
    return (
      <div className="page-frame space-y-6">
        <Skeleton className="h-[160px]" />
        <Skeleton className="h-[520px]" />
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
    <ProjectShell project={project} activePath={`/projects/${project.id}/insights`}>
      <div className="space-y-6">
        <Panel strong className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_380px]">
          <div className="space-y-4">
            <span className="section-label">机会洞察</span>
            <h2 className="text-4xl font-medium tracking-[-0.05em] text-[var(--text)]">把高频问题、弱信号和绕行行为组织成可排序的产品机会。</h2>
            <p className="hero-kicker">
              系统先将评论、竞品和技术资料拆为最小证据单元，再从中识别问题强度、场景价值、竞品缺口和不确定性。
            </p>
          </div>
          <div className="grid gap-3 sm:grid-cols-3 lg:grid-cols-1">
            <div className="metric-tile">
              <p className="text-xs text-[var(--text-soft)]">证据单元</p>
              <p className="metric-value mt-2 text-[var(--text)]">{evidence.length}</p>
            </div>
            <div className="metric-tile">
              <p className="text-xs text-[var(--text-soft)]">Top 机会</p>
              <p className="metric-value mt-2 text-[var(--accent)]">{opportunities.length}</p>
            </div>
            <div className="metric-tile">
              <p className="text-xs text-[var(--text-soft)]">高质量证据</p>
              <p className="metric-value mt-2 text-emerald-600">
                {evidence.filter((item) => item.quality_level === "high").length}
              </p>
            </div>
          </div>
        </Panel>

        <div className="grid gap-6 lg:grid-cols-[minmax(0,1.1fr)_420px]">
          <div className="space-y-6">
            {opportunities.length ? (
              opportunities.map((item) => (
                <OpportunityCard
                  key={item.id ?? item.title}
                  item={item}
                  evidenceCount={item.supporting_evidence_ids.length}
                  onOpenEvidence={(id) => setSelectedEvidence(evidenceMap.get(id) ?? null)}
                />
              ))
            ) : (
              <Panel className="text-sm text-[var(--text-soft)]">工作流尚未产生机会结果。请先在项目总览页启动工作流。</Panel>
            )}
          </div>
          <div className="space-y-6">
            <Panel className="space-y-4">
              <div className="flex items-center justify-between gap-3">
                <div>
                  <span className="section-label">证据检索</span>
                  <h3 className="mt-3 text-2xl font-medium tracking-[-0.04em] text-[var(--text)]">筛看原始依据</h3>
                </div>
                <div className="accent-chip">
                  <FunnelSimple size={16} />
                  {filteredEvidence.length} 条
                </div>
              </div>
              <label className="relative block">
                <MagnifyingGlass className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-[var(--text-soft)]" size={18} />
                <input
                  value={query}
                  onChange={(event) => setQuery(event.target.value)}
                  placeholder="搜索用户问题、痛点或场景"
                  className="surface-input pl-12"
                />
              </label>
              <div className="scroll-area max-h-[560px] space-y-3 overflow-y-auto pr-2">
                {filteredEvidence.map((item) => (
                  <button
                    key={item.id}
                    className="w-full rounded-[20px] border border-[var(--line)] bg-white/74 px-4 py-4 text-left transition hover:bg-white"
                    onClick={() => setSelectedEvidence(item)}
                  >
                    <div className="mb-2 flex items-center justify-between gap-3">
                      <p className="text-sm font-medium text-[var(--text)]">{item.summary}</p>
                      <span className="rounded-full bg-[var(--accent-soft)] px-2 py-1 text-[11px] text-[var(--accent)]">
                        {item.evidence_type}
                      </span>
                    </div>
                    <p className="line-clamp-3 text-sm leading-7 text-[var(--text-soft)]">{item.original_text}</p>
                  </button>
                ))}
                {!filteredEvidence.length ? (
                  <div className="rounded-[20px] border border-dashed border-[var(--line)] bg-white/58 px-4 py-6 text-sm text-[var(--text-soft)]">
                    没有匹配的证据内容。
                  </div>
                ) : null}
              </div>
            </Panel>
            <Panel className="space-y-4">
              <div className="flex items-center gap-2 text-sm text-[var(--text-soft)]">
                <TrendUp size={18} />
                自动筛选原则
              </div>
              <div className="space-y-3 text-sm leading-7 text-[var(--text)]">
                <p>系统优先保留问题强度高、竞品缺口清晰、可追溯证据充足的机会。</p>
                <p>若风险和未知项可能推翻机会，会在后续概念与红队阶段继续压测。</p>
              </div>
            </Panel>
          </div>
        </div>
      </div>
      <EvidenceDrawer evidence={selectedEvidence} onClose={() => setSelectedEvidence(null)} />
    </ProjectShell>
  );
}

