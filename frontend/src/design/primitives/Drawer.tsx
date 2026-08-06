import { useEffect, useRef } from "react";
import { createPortal } from "react-dom";

interface DrawerProps {
  open: boolean;
  onClose: () => void;
  title: string;
  children: React.ReactNode;
}

export function Drawer({ open, onClose, title, children }: DrawerProps) {
  const closeRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (open) closeRef.current?.focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    if (open) window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  if (!open) return null;

  return createPortal(
    <div className="fixed inset-0 z-50 flex justify-end" role="dialog" aria-modal="true" aria-label={title}>
      <div
        className="absolute inset-0 bg-black/60 backdrop-blur-sm animate-px-fade-in"
        onClick={onClose}
        aria-hidden="true"
      />
      <div className="relative flex h-full w-full max-w-md animate-px-slide-in-right flex-col overflow-y-auto border-l border-hairline bg-surface-glass p-6 shadow-elevated backdrop-blur-2xl">
        <div className="mb-5 flex items-center justify-between">
          <h2 className="font-ui text-sm font-semibold uppercase tracking-wide text-text-secondary">{title}</h2>
          <button
            ref={closeRef}
            onClick={onClose}
            className="rounded-control p-1.5 text-text-secondary transition-colors duration-150 hover:bg-white/[0.06] hover:text-text-primary"
            aria-label="Close"
          >
            ✕
          </button>
        </div>
        {children}
      </div>
    </div>,
    document.body,
  );
}
