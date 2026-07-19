import Link from "next/link";
import { Lightning, Sparkle, SquaresFour } from "@phosphor-icons/react/dist/ssr";

import { StatusBadge } from "@/components/ui/status-badge";
import type { Project } from "@/types";

const navItems = [
  { href: "", label: "总览" },
  { href: "/insights", label: "机会洞察" },
  { href: "/concepts", label: "概念挑战" },
  { href: "/proposal", label: "产品提案" },
];

export function ProjectShell({
  project,
  activePath,
  children,
}: {
  project: Project;
  activePath: string;
  children: React.ReactNode;
}) {
  return (
    <div className="page-frame">
      <header className="glass-panel panel-strong mb-6 flex flex-col gap-5 px-5 py-5 md:px-7">
        <div className="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
          <div className="space-y-3">
            <Link href="/" className="section-label">
              返回项目入口
            </Link>
            <div className="space-y-2">
              <div className="flex flex-wrap items-center gap-3">
                <h1 className="text-3xl font-medium tracking-[-0.05em] text-[var(--text)] md:text-4xl">
                  {project.name}
                </h1>
                <StatusBadge status={project.status} />
              </div>
              <p className="max-w-3xl text-sm leading-7 text-[var(--text-soft)]">
                围绕 {project.category} / {project.scenario} 场景，组织证据、机会、概念、挑战与提案输出。
              </p>
            </div>
          </div>
          <div className="grid grid-cols-3 gap-3 md:min-w-[340px]">
            <div className="metric-tile">
              <div className="mb-2 flex items-center gap-2 text-xs text-[var(--text-soft)]">
                <SquaresFour size={14} />
                用户
              </div>
              <div className="text-sm font-medium text-[var(--text)]">{project.target_users.length} 类</div>
            </div>
            <div className="metric-tile">
              <div className="mb-2 flex items-center gap-2 text-xs text-[var(--text-soft)]">
                <Sparkle size={14} />
                价格
              </div>
              <div className="text-sm font-medium text-[var(--text)]">
                {project.price_min ?? "-"} 至 {project.price_max ?? "-"}
              </div>
            </div>
            <div className="metric-tile">
              <div className="mb-2 flex items-center gap-2 text-xs text-[var(--text-soft)]">
                <Lightning size={14} />
                目标
              </div>
              <div className="text-sm font-medium text-[var(--text)]">{project.constraints.length} 项约束</div>
            </div>
          </div>
        </div>
        <nav className="flex flex-wrap gap-2">
          {navItems.map((item) => {
            const href = `/projects/${project.id}${item.href}`;
            const active = activePath === href;
            return (
              <Link
                key={item.label}
                href={href}
                className={`rounded-[20px] px-4 py-2 text-sm transition-all ${
                  active
                    ? "bg-[var(--accent)] text-white shadow-[0_12px_28px_rgba(17,116,255,0.24)]"
                    : "border border-[var(--line)] bg-white/70 text-[var(--text-soft)] hover:bg-white hover:text-[var(--text)]"
                }`}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>
      </header>
      {children}
    </div>
  );
}

