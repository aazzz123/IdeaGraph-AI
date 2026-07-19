"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, Circuitry, Lightning, Rocket, Sparkle } from "@phosphor-icons/react";

import { Panel } from "@/components/ui/panel";
import { Skeleton } from "@/components/ui/skeleton";
import { StatusBadge } from "@/components/ui/status-badge";
import { apiClient } from "@/lib/api-client";
import { formatDate } from "@/lib/formatters";
import type { Project } from "@/types";

const stages = [
  "输入任务与资料",
  "提取证据与机会",
  "生成候选概念",
  "挑战、修订、导出提案",
];

export function HomeDashboard() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    void apiClient
      .listProjects()
      .then((data) => {
        if (active) setProjects(data);
      })
      .catch((err: Error) => {
        if (active) setError(err.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="page-frame space-y-6">
      <section className="glass-panel panel-strong ink-grid overflow-hidden px-5 py-8 md:px-8 md:py-10">
        <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_360px] lg:items-end">
          <div className="space-y-5">
            <span className="section-label">IdeaGraph AI</span>
            <h1 className="hero-title max-w-4xl text-[var(--text)]">把产品调研、概念博弈和提案输出压缩进一条可演示的 AI 工作流。</h1>
            <p className="hero-kicker">
              为赛事演示而设计的产品定义系统。它不会停在“生成一些想法”，而是继续往下推进机会筛选、用户模拟、红队挑战、可行性判断与提案导出。
            </p>
            <div className="flex flex-wrap gap-3">
              <Link
                href="/projects/new"
                className="button-inline rounded-[20px] bg-[var(--accent)] px-5 py-3 text-sm font-medium text-white shadow-[0_12px_28px_rgba(17,116,255,0.24)] transition hover:bg-[var(--accent-strong)]"
              >
                创建新任务
                <ArrowRight size={18} />
              </Link>
              <span className="accent-chip">
                <Sparkle size={16} />
                证据可追溯 · 自动两轮修订
              </span>
            </div>
          </div>
          <div className="grid gap-3 sm:grid-cols-3 lg:grid-cols-1">
            <div className="metric-tile">
              <div className="mb-2 flex items-center gap-2 text-xs text-[var(--text-soft)]">
                <Circuitry size={14} />
                流程阶段
              </div>
              <div className="metric-value text-[var(--text)]">4</div>
            </div>
            <div className="metric-tile">
              <div className="mb-2 flex items-center gap-2 text-xs text-[var(--text-soft)]">
                <Rocket size={14} />
                工作流策略
              </div>
              <div className="text-sm leading-7 text-[var(--text)]">自动挑战与收敛</div>
            </div>
            <div className="metric-tile">
              <div className="mb-2 flex items-center gap-2 text-xs text-[var(--text-soft)]">
                <Lightning size={14} />
                导出结果
              </div>
              <div className="text-sm leading-7 text-[var(--text)]">JSON + DOCX</div>
            </div>
          </div>
        </div>
      </section>

      <div className="grid gap-6 lg:grid-cols-[320px_minmax(0,1fr)]">
        <Panel className="space-y-4">
          <div>
            <span className="section-label">系统路径</span>
            <h2 className="mt-3 text-2xl font-medium tracking-[-0.04em] text-[var(--text)]">演示顺序</h2>
          </div>
          <div className="space-y-3">
            {stages.map((stage, index) => (
              <div key={stage} className="rounded-[20px] border border-[var(--line)] bg-white/76 px-4 py-4">
                <p className="text-xs text-[var(--text-soft)]">阶段 {index + 1}</p>
                <p className="mt-2 text-sm leading-7 text-[var(--text)]">{stage}</p>
              </div>
            ))}
          </div>
        </Panel>

        <Panel className="space-y-4">
          <div className="flex items-center justify-between gap-3">
            <div>
              <span className="section-label">项目列表</span>
              <h2 className="mt-3 text-2xl font-medium tracking-[-0.04em] text-[var(--text)]">最近探索任务</h2>
            </div>
            <Link href="/projects/new" className="text-sm text-[var(--accent)]">
              新建任务
            </Link>
          </div>
          {loading ? (
            <div className="space-y-3">
              <Skeleton className="h-[112px]" />
              <Skeleton className="h-[112px]" />
            </div>
          ) : error ? (
            <div className="rounded-[20px] border border-[var(--line)] bg-white/76 px-4 py-5 text-sm text-rose-600">{error}</div>
          ) : projects.length ? (
            <div className="space-y-3">
              {projects.map((project) => (
                <Link
                  key={project.id}
                  href={`/projects/${project.id}`}
                  className="block rounded-[22px] border border-[var(--line)] bg-white/78 p-5 transition hover:-translate-y-[2px] hover:bg-white"
                >
                  <div className="mb-3 flex items-center justify-between gap-3">
                    <h3 className="text-lg font-medium tracking-[-0.03em] text-[var(--text)]">{project.name}</h3>
                    <StatusBadge status={project.status} />
                  </div>
                  <p className="text-sm leading-7 text-[var(--text-soft)]">{project.scenario}</p>
                  <div className="mt-4 flex items-center justify-between gap-3 text-xs text-[var(--text-soft)]">
                    <span>{project.target_users.length} 类用户</span>
                    <span>{formatDate(project.updated_at)}</span>
                  </div>
                </Link>
              ))}
            </div>
          ) : (
            <div className="rounded-[20px] border border-dashed border-[var(--line)] bg-white/58 px-4 py-6 text-sm leading-7 text-[var(--text-soft)]">
              还没有项目记录。先创建一个探索任务，把上传、解析、工作流和提案输出完整跑一遍。
            </div>
          )}
        </Panel>
      </div>
    </div>
  );
}

