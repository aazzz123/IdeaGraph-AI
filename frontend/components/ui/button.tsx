import { clsx } from "clsx";
import type { ButtonHTMLAttributes } from "react";

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "ghost";
};

export function Button({ className, variant = "primary", ...props }: ButtonProps) {
  return (
    <button
      className={clsx(
        "button-inline rounded-[20px] px-5 py-3 text-sm font-medium transition-all duration-150",
        variant === "primary" &&
          "bg-[var(--accent)] text-white shadow-[0_12px_28px_rgba(17,116,255,0.24)] hover:bg-[var(--accent-strong)]",
        variant === "secondary" &&
          "border border-[var(--line)] bg-white/80 text-[var(--text)] hover:bg-white",
        variant === "ghost" &&
          "bg-transparent text-[var(--text-soft)] hover:bg-white/60 hover:text-[var(--text)]",
        className,
      )}
      {...props}
    />
  );
}

