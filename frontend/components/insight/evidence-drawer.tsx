"use client";

import { X } from "@phosphor-icons/react";

import type { EvidenceUnit } from "@/types";

export function EvidenceDrawer({
  evidence,
  onClose,
}: {
  evidence: EvidenceUnit | null;
  onClose: () => void;
}) {
  if (!evidence) return null;

  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-slate-950/18 backdrop-blur-sm">
      <div className="scroll-area h-full w-full max-w-[520px] overflow-y-auto border-l border-[var(--line)] bg-white px-6 py-6 shadow-[0_0_60px_rgba(16,32,51,0.18)]">
        <div className="mb-6 flex items-center justify-between gap-3">
          <div>
            <p className="text-xs text-[var(--text-soft)]">证据抽屉</p>
            <h3 className="mt-2 text-2xl font-medium tracking-[-0.04em] text-[var(--text)]">{evidence.evidence_type}</h3>
          </div>
          <button className="rounded-[18px] border border-[var(--line)] p-3 text-[var(--text-soft)] hover:bg-[var(--surface-muted)]" onClick={onClose}>
            <X size={18} />
          </button>
        </div>
        <div className="space-y-4">
          <section className="rounded-[22px] border border-[var(--line)] bg-[var(--bg)] p-5">
            <p className="text-xs text-[var(--text-soft)]">原始文本</p>
            <p className="mt-3 text-sm leading-8 text-[var(--text)]">{evidence.original_text}</p>
          </section>
          <section className="rounded-[22px] border border-[var(--line)] bg-white p-5">
            <p className="text-xs text-[var(--text-soft)]">摘要</p>
            <p className="mt-3 text-sm leading-8 text-[var(--text)]">{evidence.summary}</p>
          </section>
          <section className="rounded-[22px] border border-[var(--line)] bg-white p-5">
            <p className="text-xs text-[var(--text-soft)]">来源定位</p>
            <p className="mt-3 break-all text-sm leading-8 text-[var(--text)]">{evidence.source_location}</p>
          </section>
        </div>
      </div>
    </div>
  );
}

