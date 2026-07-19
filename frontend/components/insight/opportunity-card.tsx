import { ArrowUpRight, ChartLine, WarningDiamond } from "@phosphor-icons/react/dist/ssr";

import type { ProductOpportunity } from "@/types";

export function OpportunityCard({
  item,
  evidenceCount,
  onOpenEvidence,
}: {
  item: ProductOpportunity;
  evidenceCount: number;
  onOpenEvidence: (id: string) => void;
}) {
  return (
    <article className="glass-panel panel-strong p-5 md:p-6">
      <div className="mb-4 flex items-start justify-between gap-4">
        <div>
          <p className="text-xs text-[var(--text-soft)]">Top {item.rank_order} 机会</p>
          <h3 className="mt-2 text-2xl font-medium tracking-[-0.04em] text-[var(--text)]">{item.title}</h3>
        </div>
        <div className="rounded-full bg-[var(--accent-soft)] px-3 py-2 text-sm font-medium text-[var(--accent)]">
          {item.score_detail.total?.toFixed(1) ?? "0.0"}
        </div>
      </div>
      <div className="grid gap-4 md:grid-cols-[minmax(0,1.1fr)_240px]">
        <div className="space-y-4">
          <div className="rounded-[20px] border border-[var(--line)] bg-white/80 p-4">
            <p className="text-xs text-[var(--text-soft)]">当前问题</p>
            <p className="mt-2 text-sm leading-8 text-[var(--text)]">{item.current_problem}</p>
          </div>
          <div className="rounded-[20px] border border-[var(--line)] bg-white/80 p-4">
            <p className="text-xs text-[var(--text-soft)]">现有方案缺口</p>
            <p className="mt-2 text-sm leading-8 text-[var(--text)]">{item.existing_solution_gap}</p>
          </div>
          <div className="rounded-[20px] border border-[var(--line)] bg-white/80 p-4">
            <p className="text-xs text-[var(--text-soft)]">潜在价值</p>
            <p className="mt-2 text-sm leading-8 text-[var(--text)]">{item.potential_value}</p>
          </div>
        </div>
        <div className="space-y-3">
          <div className="metric-tile">
            <div className="mb-2 flex items-center gap-2 text-xs text-[var(--text-soft)]">
              <ChartLine size={14} />
              目标用户
            </div>
            <p className="text-sm leading-7 text-[var(--text)]">{item.target_user}</p>
          </div>
          <div className="metric-tile">
            <div className="mb-2 flex items-center gap-2 text-xs text-[var(--text-soft)]">
              <ArrowUpRight size={14} />
              证据数
            </div>
            <p className="text-sm leading-7 text-[var(--text)]">{evidenceCount} 条</p>
          </div>
          <div className="metric-tile">
            <div className="mb-2 flex items-center gap-2 text-xs text-[var(--text-soft)]">
              <WarningDiamond size={14} />
              不确定项
            </div>
            <div className="space-y-2">
              {item.uncertainty_items.map((risk) => (
                <p key={risk} className="text-sm leading-7 text-[var(--text)]">
                  {risk}
                </p>
              ))}
            </div>
          </div>
          <div className="rounded-[20px] border border-[var(--line)] bg-white/80 p-4">
            <p className="mb-3 text-xs text-[var(--text-soft)]">关联证据</p>
            <div className="flex flex-wrap gap-2">
              {item.supporting_evidence_ids.map((evidenceId) => (
                <button
                  key={evidenceId}
                  className="rounded-full bg-[var(--accent-soft)] px-3 py-2 text-xs text-[var(--accent)] transition hover:bg-[var(--accent)] hover:text-white"
                  onClick={() => onOpenEvidence(evidenceId)}
                >
                  {evidenceId.slice(0, 10)}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </article>
  );
}

