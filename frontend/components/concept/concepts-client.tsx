"use client";

import { useEffect, useMemo, useState } from "react";
import { ArrowsClockwise, ShieldCheck, Sparkle, UsersThree } from "@phosphor-icons/react";

import { ProjectShell } from "@/components/layout/project-shell";
import { Panel } from "@/components/ui/panel";
import { Skeleton } from "@/components/ui/skeleton";
import { apiClient } from "@/lib/api-client";
import { useProject } from "@/hooks/use-project";
import type { EvaluationRead, ProductConcept } from "@/types";

function EvaluationGroup({
  title,
  items,
}: {
  title: string;
  items: EvaluationRead[];
}) {
  return (
    <div className="space-y-3">
      <div className="flex items-center gap-2 text-sm text-[var(--text-soft)]">{title}</div>
      {items.length ? (
        items.map((item) => (
          <div key={item.id} className="rounded-[20px] border border-[var(--line)] bg-white/76 p-4">
            <div className="mb-2 flex items-center justify-between gap-3">
              <p className="text-sm font-medium text-[var(--text)]">{item.evaluator_name}</p>
              <span className="text-xs text-[var(--text-soft)]">Round {item.round_number}</span>
            </div>
            <pre className="whitespace-pre-wrap break-words text-sm leading-7 text-[var(--text-soft)]">
              {JSON.stringify(item.result, null, 2)}
            </pre>
          </div>
        ))
      ) : (
        <div className="rounded-[20px] border border-dashed border-[var(--line)] bg-white/58 px-4 py-5 text-sm text-[var(--text-soft)]">
          暂无该类型评价。
        </div>
      )}
    </div>
  );
}

export function ConceptsClient({ projectId }: { projectId: string }) {
  const { project, loading: projectLoading, error: projectError } = useProject(projectId);
  const [concepts, setConcepts] = useState<ProductConcept[]>([]);
  const [selectedConceptId, setSelectedConceptId] = useState<string | null>(null);
  const [evaluations, setEvaluations] = useState<EvaluationRead[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      try {
        const conceptData = await apiClient.getConcepts(projectId);
        if (!active) return;
        setConcepts(conceptData.items);
        const firstConceptId = conceptData.items[0]?.id ?? null;
        setSelectedConceptId(firstConceptId);
        if (firstConceptId) {
          try {
            const evaluationData = await apiClient.getConceptEvaluations(firstConceptId);
            if (active) setEvaluations(evaluationData.items);
          } catch (evaluationError) {
            if (!active) return;
            const message = evaluationError instanceof Error ? evaluationError.message : "";
            if (message.includes("not found")) {
              setEvaluations([]);
            } else {
              setError(message || "评价读取失败");
            }
          }
        }
      } catch (err) {
        if (!active) return;
        setError(err instanceof Error ? err.message : "概念读取失败");
      } finally {
        if (active) setLoading(false);
      }
    }
    void load();
    return () => {
      active = false;
    };
  }, [projectId]);

  async function selectConcept(conceptId: string) {
    setSelectedConceptId(conceptId);
    try {
      const evaluationData = await apiClient.getConceptEvaluations(conceptId);
      setEvaluations(evaluationData.items);
    } catch (err) {
      const message = err instanceof Error ? err.message : "评价读取失败";
      if (message.includes("not found")) {
        setEvaluations([]);
      } else {
        setError(message);
      }
    }
  }

  const selectedConcept = useMemo(
    () => concepts.find((item) => item.id === selectedConceptId) ?? concepts[0] ?? null,
    [concepts, selectedConceptId],
  );
  const userEvaluations = evaluations.filter((item) => item.evaluator_type === "user");
  const redTeamEvaluations = evaluations.filter((item) => item.evaluator_type === "red_team");
  const feasibilityEvaluations = evaluations.filter((item) => item.evaluator_type === "feasibility");

  if (projectLoading || loading) {
    return (
      <div className="page-frame space-y-6">
        <Skeleton className="h-[160px]" />
        <Skeleton className="h-[640px]" />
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
    <ProjectShell project={project} activePath={`/projects/${project.id}/concepts`}>
      <div className="grid gap-6 xl:grid-cols-[320px_minmax(0,1fr)]">
        <Panel className="space-y-4">
          <div>
            <span className="section-label">候选概念</span>
            <h2 className="mt-3 text-2xl font-medium tracking-[-0.04em] text-[var(--text)]">选择一个版本查看挑战结果</h2>
          </div>
          <div className="space-y-3">
            {concepts.length ? (
              concepts.map((concept) => {
                const active = concept.id === selectedConceptId;
                return (
                  <button
                    key={concept.id}
                    onClick={() => concept.id && void selectConcept(concept.id)}
                    className={`w-full rounded-[22px] border px-4 py-4 text-left transition ${
                      active
                        ? "border-[var(--accent)] bg-[var(--accent-soft)]"
                        : "border-[var(--line)] bg-white/72 hover:bg-white"
                    }`}
                  >
                    <p className="text-sm text-[var(--text-soft)]">Version {concept.version}</p>
                    <h3 className="mt-2 text-lg font-medium tracking-[-0.03em] text-[var(--text)]">{concept.name}</h3>
                    <p className="mt-2 text-sm leading-7 text-[var(--text-soft)]">{concept.positioning}</p>
                  </button>
                );
              })
            ) : (
              <div className="rounded-[20px] border border-dashed border-[var(--line)] bg-white/58 px-4 py-5 text-sm text-[var(--text-soft)]">
                工作流尚未产生概念结果。
              </div>
            )}
          </div>
        </Panel>

        <div className="space-y-6">
          {selectedConcept ? (
            <>
              <Panel strong className="space-y-5">
                <div className="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
                  <div className="space-y-3">
                    <span className="section-label">概念定位</span>
                    <h2 className="text-4xl font-medium tracking-[-0.05em] text-[var(--text)]">{selectedConcept.name}</h2>
                    <p className="hero-kicker max-w-3xl">{selectedConcept.positioning}</p>
                  </div>
                  <div className="accent-chip">
                    <ArrowsClockwise size={16} />
                    Round {selectedConcept.round_number}
                  </div>
                </div>
                <div className="grid gap-4 md:grid-cols-2">
                  <div className="rounded-[20px] border border-[var(--line)] bg-white/80 p-5">
                    <p className="text-xs text-[var(--text-soft)]">核心价值</p>
                    <p className="mt-3 text-sm leading-8 text-[var(--text)]">{selectedConcept.core_value}</p>
                  </div>
                  <div className="rounded-[20px] border border-[var(--line)] bg-white/80 p-5">
                    <p className="text-xs text-[var(--text-soft)]">产品形态</p>
                    <p className="mt-3 text-sm leading-8 text-[var(--text)]">{selectedConcept.product_form}</p>
                  </div>
                </div>
                <div className="grid gap-4 md:grid-cols-3">
                  <div className="metric-tile">
                    <p className="mb-3 flex items-center gap-2 text-xs text-[var(--text-soft)]">
                      <Sparkle size={14} />
                      关键功能
                    </p>
                    <div className="space-y-2">
                      {selectedConcept.key_features.map((item) => (
                        <p key={item} className="text-sm leading-7 text-[var(--text)]">
                          {item}
                        </p>
                      ))}
                    </div>
                  </div>
                  <div className="metric-tile">
                    <p className="mb-3 flex items-center gap-2 text-xs text-[var(--text-soft)]">
                      <UsersThree size={14} />
                      差异化
                    </p>
                    <div className="space-y-2">
                      {selectedConcept.differentiation.map((item) => (
                        <p key={item} className="text-sm leading-7 text-[var(--text)]">
                          {item}
                        </p>
                      ))}
                    </div>
                  </div>
                  <div className="metric-tile">
                    <p className="mb-3 flex items-center gap-2 text-xs text-[var(--text-soft)]">
                      <ShieldCheck size={14} />
                      风险
                    </p>
                    <div className="space-y-2">
                      {selectedConcept.risks.map((item) => (
                        <p key={item} className="text-sm leading-7 text-[var(--text)]">
                          {item}
                        </p>
                      ))}
                    </div>
                  </div>
                </div>
                {selectedConcept.revision_reason ? (
                  <div className="rounded-[20px] border border-[var(--line)] bg-[var(--accent-soft)] p-5">
                    <p className="text-xs text-[var(--accent)]">修订原因</p>
                    <p className="mt-3 text-sm leading-8 text-[var(--text)]">{selectedConcept.revision_reason}</p>
                  </div>
                ) : null}
              </Panel>
              <div className="grid gap-6 xl:grid-cols-3">
                <Panel>
                  <EvaluationGroup title="AI 用户模拟" items={userEvaluations} />
                </Panel>
                <Panel>
                  <EvaluationGroup title="红队挑战" items={redTeamEvaluations} />
                </Panel>
                <Panel>
                  <EvaluationGroup title="可行性评估" items={feasibilityEvaluations} />
                </Panel>
              </div>
            </>
          ) : (
            <Panel className="text-sm text-[var(--text-soft)]">尚未生成候选概念，请先完成工作流。</Panel>
          )}
        </div>
      </div>
    </ProjectShell>
  );
}
