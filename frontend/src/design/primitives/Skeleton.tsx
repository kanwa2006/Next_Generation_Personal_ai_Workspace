export function Skeleton({ className = "" }: { className?: string }) {
  return (
    <div
      className={`animate-px-shimmer rounded-control bg-[linear-gradient(90deg,var(--px-color-surface-raised)_25%,rgba(167,139,250,0.14)_50%,var(--px-color-surface-raised)_75%)] bg-[length:200%_100%] ${className}`}
      aria-hidden="true"
    />
  );
}
