import { ChartLineUp, Clock, CompassTool, MagnifyingGlass } from "@phosphor-icons/react/dist/ssr";

import { Panel } from "@/components/ui/panel";
import { formatDate, summarizeList } from "@/lib/formatters";
import type { Project } from "@/types";

export function ProjectSummary({ project }: { project: Project }) {
  return (
    <Panel strong className="space-y-6">
      <div className="grid gap-4 md:grid-cols-2">
        <div className="metric-tile">
          <div className="mb-3 flex items-center gap-2 text-xs text-[var(--text-soft)]">
            <CompassTool size={14} />
            核心场景
          </div>
          <p className="text-lg font-medium tracking-[-0.03em] text-[var(--text)]">{project.scenario}</p>
        </div>
        <div className="metric-tile">
          <div className="mb-3 flex items-center gap-2 text-xs text-[var(--text-soft)]">
            <MagnifyingGlass size={14} />
            目标市场
          </div>
          <p className="text-lg font-medium tracking-[-0.03em] text-[var(--text)]">{project.target_market}</p>
        </div>
        <div className="metric-tile">
          <div className="mb-3 flex items-center gap-2 text-xs text-[var(--text-soft)]">
            <ChartLineUp size={14} />
            目标用户
          </div>
          <p className="text-sm leading-7 text-[var(--text)]">{summarizeList(project.target_users)}</p>
        </div>
        <div className="metric-tile">
          <div className="mb-3 flex items-center gap-2 text-xs text-[var(--text-soft)]">
            <Clock size={14} />
            更新时间
          </div>
          <p className="text-sm leading-7 text-[var(--text)]">{formatDate(project.updated_at)}</p>
        </div>
      </div>
      <div className="rounded-[20px] border border-[var(--line)] bg-white/72 p-5">
        <p className="text-xs text-[var(--text-soft)]">探索目标</p>
        <p className="mt-3 text-sm leading-8 text-[var(--text)]">{project.exploration_goal}</p>
      </div>
    </Panel>
  );
}
