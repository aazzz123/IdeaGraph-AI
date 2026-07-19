"use client";

import { startTransition, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowRight, Files, RocketLaunch, Sparkle, SpinnerGap } from "@phosphor-icons/react";

import { apiClient } from "@/lib/api-client";
import { Button } from "@/components/ui/button";
import { Panel } from "@/components/ui/panel";
import { FileUploader } from "@/components/upload/file-uploader";
import { UploadedFileList } from "@/components/upload/uploaded-file-list";
import type { Project, SourceFile, WorkflowStartResponse } from "@/types";

const initialState = {
  name: "差旅多设备充电产品探索",
  category: "移动充电",
  scenario: "差旅多设备充电",
  target_market: "中国市场",
  target_users: "高频商务差旅用户, 多设备移动办公用户",
  price_min: "299",
  price_max: "699",
  exploration_goal: "降低多设备充电中的操作和携带负担",
  constraints: "安全, 重量, 功率分配, 价格",
};

export function ProjectTaskForm() {
  const router = useRouter();
  const [form, setForm] = useState(initialState);
  const [project, setProject] = useState<Project | null>(null);
  const [files, setFiles] = useState<SourceFile[]>([]);
  const [creating, setCreating] = useState(false);
  const [parsing, setParsing] = useState(false);
  const [starting, setStarting] = useState(false);
  const [run, setRun] = useState<WorkflowStartResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const parsedPreview = useMemo(
    () => ({
      users: form.target_users.split(",").map((item) => item.trim()).filter(Boolean),
      constraints: form.constraints.split(",").map((item) => item.trim()).filter(Boolean),
    }),
    [form.target_users, form.constraints],
  );

  async function refreshFiles(projectId: string) {
    const nextFiles = await apiClient.listFiles(projectId);
    setFiles(nextFiles);
  }

  async function handleCreateProject() {
    setCreating(true);
    setError(null);
    try {
      const created = await apiClient.createProject({
        name: form.name,
        category: form.category,
        scenario: form.scenario,
        target_market: form.target_market,
        target_users: parsedPreview.users,
        price_min: form.price_min ? Number(form.price_min) : null,
        price_max: form.price_max ? Number(form.price_max) : null,
        exploration_goal: form.exploration_goal,
        constraints: parsedPreview.constraints,
      });
      setProject(created);
      await refreshFiles(created.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "项目创建失败");
    } finally {
      setCreating(false);
    }
  }

  async function handleParseAndStart() {
    if (!project) return;
    setParsing(true);
    setError(null);
    try {
      await apiClient.parseFiles(project.id);
      await refreshFiles(project.id);
      setParsing(false);
      setStarting(true);
      const workflowRun = await apiClient.startWorkflow(project.id);
      setRun(workflowRun);
      startTransition(() => {
        router.push(`/projects/${project.id}?run=${workflowRun.run_id}`);
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : "工作流启动失败");
    } finally {
      setParsing(false);
      setStarting(false);
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[minmax(0,1.1fr)_420px]">
      <Panel strong className="ink-grid">
        <div className="mb-8 space-y-4">
          <span className="section-label">任务输入</span>
          <h1 className="hero-title max-w-4xl text-[var(--text)]">让证据驱动产品机会，再让挑战推动概念收敛。</h1>
          <p className="hero-kicker">
            这一页负责定义比赛演示任务、录入品类边界并准备资料。完成后系统会自动进入机会发现、概念生成、用户模拟、红队挑战和提案输出。
          </p>
        </div>
        <div className="grid gap-4 md:grid-cols-2">
          <label className="space-y-2 md:col-span-2">
            <span className="text-sm text-[var(--text-soft)]">任务名称</span>
            <input
              className="surface-input"
              value={form.name}
              onChange={(event) => setForm((prev) => ({ ...prev, name: event.target.value }))}
            />
          </label>
          <label className="space-y-2">
            <span className="text-sm text-[var(--text-soft)]">品类</span>
            <input
              className="surface-input"
              value={form.category}
              onChange={(event) => setForm((prev) => ({ ...prev, category: event.target.value }))}
            />
          </label>
          <label className="space-y-2">
            <span className="text-sm text-[var(--text-soft)]">核心场景</span>
            <input
              className="surface-input"
              value={form.scenario}
              onChange={(event) => setForm((prev) => ({ ...prev, scenario: event.target.value }))}
            />
          </label>
          <label className="space-y-2">
            <span className="text-sm text-[var(--text-soft)]">目标市场</span>
            <input
              className="surface-input"
              value={form.target_market}
              onChange={(event) => setForm((prev) => ({ ...prev, target_market: event.target.value }))}
            />
          </label>
          <label className="space-y-2">
            <span className="text-sm text-[var(--text-soft)]">价格区间</span>
            <div className="grid grid-cols-2 gap-3">
              <input
                className="surface-input"
                value={form.price_min}
                onChange={(event) => setForm((prev) => ({ ...prev, price_min: event.target.value }))}
              />
              <input
                className="surface-input"
                value={form.price_max}
                onChange={(event) => setForm((prev) => ({ ...prev, price_max: event.target.value }))}
              />
            </div>
          </label>
          <label className="space-y-2 md:col-span-2">
            <span className="text-sm text-[var(--text-soft)]">目标用户</span>
            <textarea
              className="surface-input min-h-[96px]"
              value={form.target_users}
              onChange={(event) => setForm((prev) => ({ ...prev, target_users: event.target.value }))}
            />
          </label>
          <label className="space-y-2 md:col-span-2">
            <span className="text-sm text-[var(--text-soft)]">探索目标</span>
            <textarea
              className="surface-input min-h-[120px]"
              value={form.exploration_goal}
              onChange={(event) => setForm((prev) => ({ ...prev, exploration_goal: event.target.value }))}
            />
          </label>
          <label className="space-y-2 md:col-span-2">
            <span className="text-sm text-[var(--text-soft)]">设计约束</span>
            <textarea
              className="surface-input min-h-[96px]"
              value={form.constraints}
              onChange={(event) => setForm((prev) => ({ ...prev, constraints: event.target.value }))}
            />
          </label>
        </div>
        <div className="mt-6 flex flex-wrap gap-3">
          <Button onClick={handleCreateProject} disabled={creating}>
            {creating ? <SpinnerGap size={18} className="animate-spin" /> : <Sparkle size={18} />}
            创建探索项目
          </Button>
          {project ? (
            <Button variant="secondary" onClick={() => router.push(`/projects/${project.id}`)}>
              查看项目总览
              <ArrowRight size={18} />
            </Button>
          ) : null}
        </div>
        {error ? <p className="mt-4 text-sm text-rose-600">{error}</p> : null}
      </Panel>

      <div className="space-y-6">
        <Panel className="space-y-5">
          <div className="flex items-center justify-between gap-3">
            <div>
              <span className="section-label">预览</span>
              <h2 className="mt-3 text-2xl font-medium tracking-[-0.04em] text-[var(--text)]">任务边界摘要</h2>
            </div>
            <div className="accent-chip">
              <Files size={16} />
              自动两轮修订
            </div>
          </div>
          <div className="grid gap-3">
            <div className="metric-tile">
              <p className="text-xs text-[var(--text-soft)]">目标用户组合</p>
              <p className="mt-2 text-sm leading-7 text-[var(--text)]">{parsedPreview.users.join(" / ")}</p>
            </div>
            <div className="metric-tile">
              <p className="text-xs text-[var(--text-soft)]">探索目标</p>
              <p className="mt-2 text-sm leading-7 text-[var(--text)]">{form.exploration_goal}</p>
            </div>
            <div className="metric-tile">
              <p className="text-xs text-[var(--text-soft)]">约束清单</p>
              <p className="mt-2 text-sm leading-7 text-[var(--text)]">{parsedPreview.constraints.join(" / ")}</p>
            </div>
          </div>
        </Panel>

        <Panel className="space-y-5">
          <div>
            <span className="section-label">资料准备</span>
            <h2 className="mt-3 text-2xl font-medium tracking-[-0.04em] text-[var(--text)]">上传并启动</h2>
          </div>
          {project ? (
            <>
              <FileUploader projectId={project.id} onUploaded={() => refreshFiles(project.id)} />
              <UploadedFileList files={files} />
              <Button onClick={handleParseAndStart} disabled={parsing || starting || files.length === 0} className="w-full">
                {parsing || starting ? <SpinnerGap size={18} className="animate-spin" /> : <RocketLaunch size={18} />}
                {parsing ? "正在解析资料" : starting ? "正在启动工作流" : "解析资料并启动工作流"}
              </Button>
              {run ? <p className="text-sm text-[var(--text-soft)]">工作流已创建，正在跳转到项目总览页。</p> : null}
            </>
          ) : (
            <div className="rounded-[20px] border border-dashed border-[var(--line)] bg-white/58 px-5 py-6 text-sm leading-7 text-[var(--text-soft)]">
              先创建项目，再上传资料并进入工作流。
            </div>
          )}
        </Panel>
      </div>
    </div>
  );
}
