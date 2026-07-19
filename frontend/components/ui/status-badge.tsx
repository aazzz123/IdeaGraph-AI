import { clsx } from "clsx";

import { formatStatus } from "@/lib/formatters";

const badgeStyles: Record<string, string> = {
  draft: "bg-slate-100 text-slate-700",
  ready: "bg-cyan-100 text-cyan-800",
  running: "bg-blue-100 text-blue-800",
  completed: "bg-emerald-100 text-emerald-800",
  failed: "bg-rose-100 text-rose-800",
  pending: "bg-slate-100 text-slate-700",
};

const dotStyles: Record<string, string> = {
  draft: "bg-slate-500",
  ready: "bg-cyan-500",
  running: "bg-blue-500",
  completed: "bg-emerald-500",
  failed: "bg-rose-500",
  pending: "bg-slate-500",
};

export function StatusBadge({ status }: { status: string }) {
  return (
    <span
      className={clsx(
        "inline-flex items-center gap-2 rounded-full px-3 py-1 text-xs font-medium",
        badgeStyles[status] ?? "bg-slate-100 text-slate-700",
      )}
    >
      <span className={clsx("status-dot", dotStyles[status] ?? "bg-slate-500")} />
      {formatStatus(status)}
    </span>
  );
}

