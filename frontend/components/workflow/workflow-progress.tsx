"use client";

import { CheckCircle, ClockCounterClockwise, Pulse } from "@phosphor-icons/react";

import type { WorkflowEvent, WorkflowRun } from "@/types";

export function WorkflowProgress({
  run,
  events,
}: {
  run: WorkflowRun | null;
  events: WorkflowEvent[];
}) {
  const latest = events[events.length - 1];

  return (
    <div className="space-y-5">
      <div className="rounded-[22px] border border-[var(--line)] bg-white/78 p-5">
        <div className="mb-4 flex items-center justify-between gap-4">
          <div>
            <p className="text-sm text-[var(--text-soft)]">工作流进度</p>
            <h3 className="mt-1 text-2xl font-medium tracking-[-0.04em] text-[var(--text)]">
              {run ? `${run.progress}%` : "尚未启动"}
            </h3>
          </div>
          <div className="rounded-full bg-[var(--accent-soft)] p-3 text-[var(--accent)]">
            {run?.status === "completed" ? <CheckCircle size={20} /> : run?.status === "running" ? <Pulse size={20} /> : <ClockCounterClockwise size={20} />}
          </div>
        </div>
        <div className="h-3 rounded-full bg-[var(--surface-muted)]">
          <div
            className="h-full rounded-full bg-[var(--accent)] transition-all duration-500"
            style={{ width: `${run?.progress ?? 0}%` }}
          />
        </div>
        <p className="mt-4 text-sm leading-7 text-[var(--text-soft)]">
          {latest?.message || "创建任务并解析资料后，系统会按机会发现、概念生成、挑战与提案阶段顺序推进。"}
        </p>
      </div>
      <div className="scroll-area max-h-[280px] space-y-3 overflow-y-auto pr-2">
        {events.length ? (
          events.map((event, index) => (
            <div key={`${event.step}-${index}`} className="rounded-[20px] border border-[var(--line)] bg-white/72 px-4 py-4">
              <div className="mb-2 flex items-center justify-between gap-3">
                <p className="text-sm font-medium text-[var(--text)]">{event.step_name}</p>
                <span className="text-xs text-[var(--text-soft)]">{event.progress}%</span>
              </div>
              <p className="text-sm leading-7 text-[var(--text-soft)]">{event.message}</p>
            </div>
          ))
        ) : (
          <div className="rounded-[20px] border border-dashed border-[var(--line)] bg-white/58 px-4 py-6 text-sm text-[var(--text-soft)]">
            进度流还没有事件。启动工作流后，这里会显示每个节点的实时状态。
          </div>
        )}
      </div>
    </div>
  );
}

