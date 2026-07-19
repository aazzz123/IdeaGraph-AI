import { clsx } from "clsx";
import type { ReactNode } from "react";

export function Panel({
  children,
  className,
  strong = false,
}: {
  children: ReactNode;
  className?: string;
  strong?: boolean;
}) {
  return (
    <section className={clsx("glass-panel p-5 md:p-6", strong && "panel-strong", className)}>
      {children}
    </section>
  );
}

