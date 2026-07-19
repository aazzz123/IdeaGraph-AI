"use client";

import { useState } from "react";
import { FileArrowUp, SpinnerGap } from "@phosphor-icons/react";

import { apiClient } from "@/lib/api-client";
import { Button } from "@/components/ui/button";

const options = [
  { value: "competitor", label: "竞品参数" },
  { value: "review", label: "用户评论" },
  { value: "research", label: "评测资料" },
  { value: "technical", label: "技术资料" },
  { value: "other", label: "其他资料" },
];

export function FileUploader({
  projectId,
  onUploaded,
}: {
  projectId: string;
  onUploaded: () => Promise<void> | void;
}) {
  const [pending, setPending] = useState(false);
  const [sourceType, setSourceType] = useState("review");
  const [error, setError] = useState<string | null>(null);

  async function handleChange(event: React.ChangeEvent<HTMLInputElement>) {
    const files = Array.from(event.target.files ?? []);
    if (!files.length) return;
    setPending(true);
    setError(null);
    try {
      for (const file of files) {
        await apiClient.uploadFile(projectId, file, sourceType);
      }
      await onUploaded();
      event.target.value = "";
    } catch (err) {
      setError(err instanceof Error ? err.message : "上传失败");
    } finally {
      setPending(false);
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-col gap-3 md:flex-row md:items-center">
        <select
          value={sourceType}
          onChange={(event) => setSourceType(event.target.value)}
          className="surface-input md:max-w-[220px]"
        >
          {options.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
        <label className="button-inline cursor-pointer rounded-[20px] border border-dashed border-[var(--line-strong)] bg-white/75 px-5 py-3 text-sm text-[var(--text)] transition hover:bg-white">
          {pending ? <SpinnerGap size={18} className="animate-spin" /> : <FileArrowUp size={18} />}
          选择资料文件
          <input type="file" multiple className="hidden" onChange={handleChange} disabled={pending} />
        </label>
        <Button type="button" variant="ghost" disabled className="justify-start px-0">
          支持 CSV、PDF、DOCX、TXT
        </Button>
      </div>
      {error ? <p className="text-sm text-rose-600">{error}</p> : null}
    </div>
  );
}

