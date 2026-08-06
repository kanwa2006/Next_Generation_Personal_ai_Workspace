import { useRunStreamStore } from "@/stores/runStream";

// The four stages that run live, in order, before the user is asked to
// approve anything (docs/04). Shown eagerly so the whole staircase is
// visible from the first paint — status per node comes from the live SSE
// stream in useRunStreamStore, never invented here.
const EXPECTED_STAGES: { stage: string; label: string }[] = [
  { stage: "interpret", label: "Reading your goal" },
  { stage: "retrieve", label: "Gathering context from your workspace" },
  { stage: "plan", label: "Building a plan" },
  { stage: "ground", label: "Checking every claim against its source" },
];

export function Orchestrating() {
  const lines = useRunStreamStore((s) => s.lines);
  const evidence = useRunStreamStore((s) => s.evidence);

  const byStage = new Map(lines.map((l) => [l.stage, l]));

  return (
    <div className="flex flex-col gap-8" aria-live="polite">
      <ol className="flex flex-col gap-0.5">
        {EXPECTED_STAGES.map((expected, i) => {
          const live = byStage.get(expected.stage);
          const status: "done" | "active" | "pending" = live?.status === "done" ? "done" : live ? "active" : "pending";
          const label = live?.label ?? expected.label;
          const isLast = i === EXPECTED_STAGES.length - 1;

          return (
            <li key={expected.stage} className="flex gap-3.5">
              <div className="flex flex-col items-center">
                <span
                  className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-full border text-xs font-medium transition-all duration-300 ${
                    status === "done"
                      ? "border-positive/40 bg-positive/10 text-positive"
                      : status === "active"
                        ? "animate-px-glow-pulse border-accent-highlight bg-accent-gradient text-white"
                        : "border-hairline bg-transparent text-text-tertiary"
                  }`}
                >
                  {status === "done" ? "✓" : status === "active" ? "" : i + 1}
                  {status === "active" && <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-white" />}
                </span>
                {!isLast && (
                  <span
                    className={`my-0.5 h-6 w-px transition-colors duration-500 ${
                      status === "done" ? "bg-positive/40" : "bg-hairline"
                    }`}
                  />
                )}
              </div>
              <div className={`pb-6 pt-0.5 text-sm ${status === "pending" ? "text-text-tertiary" : "text-text-primary"}`}>
                {label}
              </div>
            </li>
          );
        })}
      </ol>

      {evidence.length > 0 && (
        <div className="animate-px-fade-in">
          <p className="mb-2.5 text-xs font-medium uppercase tracking-wide text-text-tertiary">Evidence found</p>
          <div className="flex flex-wrap gap-2">
            {evidence.map((e, i) => (
              <span
                key={e.itemId}
                style={{ animationDelay: `${i * 30}ms` }}
                className="animate-px-scale-in rounded-full border border-hairline bg-surface px-2.5 py-1 text-xs text-text-secondary"
              >
                {e.title}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
