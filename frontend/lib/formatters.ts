export function formatDate(value?: string | null): string {
  if (!value) return "未记录";
  return new Intl.DateTimeFormat("zh-CN", {
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  }).format(new Date(value));
}

export function formatStatus(status: string): string {
  const map: Record<string, string> = {
    draft: "草稿",
    ready: "待运行",
    running: "执行中",
    completed: "已完成",
    failed: "失败",
    pending: "等待中",
  };
  return map[status] ?? status;
}

export function formatScore(value?: number | null): string {
  if (typeof value !== "number") return "未评分";
  return value.toFixed(1);
}

export function summarizeList(items: string[], empty = "暂无"): string {
  return items.length ? items.join(" / ") : empty;
}
