import { FileText, WarningCircle } from "@phosphor-icons/react/dist/ssr";

import { formatDate } from "@/lib/formatters";
import type { SourceFile } from "@/types";

export function UploadedFileList({ files }: { files: SourceFile[] }) {
  if (!files.length) {
    return (
      <div className="rounded-[20px] border border-dashed border-[var(--line)] bg-white/55 px-5 py-6 text-sm text-[var(--text-soft)]">
        还没有上传资料。建议先放入竞品参数、评论样本和技术限制资料。
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {files.map((file) => (
        <div
          key={file.id}
          className="flex flex-col gap-2 rounded-[20px] border border-[var(--line)] bg-white/78 px-4 py-4 md:flex-row md:items-center md:justify-between"
        >
          <div className="flex items-start gap-3">
            <div className="rounded-2xl bg-[var(--accent-soft)] p-3 text-[var(--accent)]">
              <FileText size={18} />
            </div>
            <div className="space-y-1">
              <p className="text-sm font-medium text-[var(--text)]">{file.filename}</p>
              <p className="text-xs text-[var(--text-soft)]">
                {file.source_type} · {file.file_type.toUpperCase()} · {formatDate(file.created_at)}
              </p>
            </div>
          </div>
          <div className="text-sm text-[var(--text-soft)]">
            {file.parse_status === "failed" ? (
              <span className="inline-flex items-center gap-2 text-rose-600">
                <WarningCircle size={16} />
                {file.parse_error || "解析失败"}
              </span>
            ) : (
              <span>解析状态：{file.parse_status}</span>
            )}
          </div>
        </div>
      ))}
    </div>
  );
}

