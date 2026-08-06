import { Link, useParams } from "react-router-dom";

import { Badge } from "@/design/primitives/Badge";
import { Button } from "@/design/primitives/Button";
import { Card } from "@/design/primitives/Card";
import { Skeleton } from "@/design/primitives/Skeleton";

import { ActionDeck } from "./ActionDeck/ActionDeck";
import { Brief } from "./Brief/Brief";
import { Learning } from "./phases/Learning";
import { Orchestrating } from "./phases/Orchestrating";
import { useCancelRun, useExecuteRun, useRun } from "./useRun";
import { useRunStream } from "./useRunStream";

const KIND_DONE_LABEL: Record<string, string> = {
  send_email: "Emails Sent",
  create_event: "Events Created",
  update_event: "Calendar Updated",
  share_document: "Documents Shared",
  create_note: "Notes Created",
  create_task: "Tasks Created",
  delete_thread: "Threads Archived",
};

const STATUS_META: Record<string, { label: string; dot?: string }> = {
  running: { label: "Working on it…", dot: "bg-accent-highlight" },
  awaiting_approval: { label: "Ready for your review" },
  degraded: { label: "Ready for your review" },
  executing: { label: "Executing…", dot: "bg-accent-highlight" },
  done: { label: "Done" },
  closed: { label: "Closed" },
  failed: { label: "Couldn't complete" },
};

export function RunPage() {
  const { runId } = useParams<{ runId: string }>();
  const { data: run, isLoading } = useRun(runId);
  const execute = useExecuteRun(runId ?? "");
  const cancel = useCancelRun(runId ?? "");
  useRunStream(runId);

  if (isLoading || !run) {
    return (
      <div className="mx-auto max-w-3xl px-6 py-10">
        <Skeleton className="h-8 w-2/3" />
        <div className="mt-6 flex flex-col gap-3">
          <Skeleton className="h-4 w-full" />
          <Skeleton className="h-4 w-5/6" />
          <Skeleton className="h-4 w-3/4" />
        </div>
      </div>
    );
  }

  const isOrchestrating = run.status === "running";
  const isDeciding = run.status === "awaiting_approval" || run.status === "degraded";
  const isExecuting = run.status === "executing";
  const isDone = run.status === "done";
  const isClosed = run.status === "closed";
  const isFailed = run.status === "failed";

  const hasUndecided = run.actions.some((a) => a.status === "proposed");
  const hasApproved = run.actions.some((a) => a.status === "approved");
  const summary = run.execution_summary;
  const statusMeta = STATUS_META[run.status];

  return (
    <div className="mx-auto max-w-3xl px-6 py-10">
      <header className="mb-6 flex items-center justify-between">
        <Link
          to="/"
          className="flex items-center gap-1.5 text-sm text-text-secondary transition-colors duration-150 hover:text-text-primary"
        >
          ← Workspace
        </Link>
        {isOrchestrating && (
          <button
            onClick={() => cancel.mutate()}
            className="text-sm text-text-tertiary transition-colors duration-150 hover:text-destructive"
          >
            Cancel
          </button>
        )}
      </header>

      <h1 className="mb-1.5 font-ui text-2xl font-semibold tracking-tight text-text-primary">{run.goal_text}</h1>
      <p className="mb-7 flex items-center gap-1.5 text-sm text-text-tertiary">
        {statusMeta?.dot && <span className={`h-1.5 w-1.5 animate-pulse rounded-full ${statusMeta.dot}`} />}
        {statusMeta?.label}
      </p>

      {run.status === "degraded" && (
        <div className="mb-6 flex items-start gap-2.5 rounded-control border border-caution/25 bg-caution/[0.06] p-3.5 text-sm text-caution">
          <span aria-hidden="true">⚠</span>
          Praxis couldn't build a full plan this time, so this brief shows only what was found. You can retry.
        </div>
      )}

      {isFailed && (
        <div className="rounded-surface border border-destructive/25 bg-destructive/[0.06] p-5 text-sm text-text-primary">
          {run.failure_message ?? "Something went wrong."}
        </div>
      )}

      {isOrchestrating && (
        <div className="animate-px-fade-in">
          <Orchestrating />
        </div>
      )}

      {/* Hierarchy: the AI Brief is the primary deliverable, full width, at the
          top — the proposed actions are a secondary, supporting decision that
          follows it (docs/UX hotfix). */}
      {(isDeciding || isExecuting || isDone || isClosed) && run.brief && (
        <div className="flex flex-col gap-9">
          <Brief brief={run.brief} relatedItems={run.related_items} />

          <div className="flex flex-col gap-4 border-t border-hairline pt-8">
            <h2 className="font-ui text-xs font-semibold uppercase tracking-wide text-text-secondary">Proposed Actions</h2>
            {run.suppressed_notice && (
              <p className="text-xs text-text-tertiary">{run.suppressed_notice}</p>
            )}
            <ActionDeck runId={run.run_id} actions={run.actions} />
            {execute.isError && (
              <p role="alert" className="text-sm text-destructive">
                Couldn't start execution. Please try again.
              </p>
            )}
            {isDeciding && hasApproved && !hasUndecided && (
              <Button variant="primary" onClick={() => execute.mutate(undefined)} disabled={execute.isPending} className="self-start">
                {execute.isPending ? "Starting…" : "Execute"}
              </Button>
            )}
          </div>
        </div>
      )}

      {(isDone || isClosed) && run.learn_offer && (
        <div className="mt-8 animate-px-slide-up">
          <Learning runId={run.run_id} statement={run.learn_offer.statement} />
        </div>
      )}

      {(isDone || isClosed) && summary && (
        <Card glass className="mt-8 animate-px-slide-up border-hairline-strong/40 p-6">
          <div className="mb-5 flex items-center gap-2">
            <Badge tone="positive">Execution Summary</Badge>
          </div>

          <dl className="mb-5 grid grid-cols-2 gap-5 sm:grid-cols-4">
            <Stat label="Completed" value={summary.done} />
            <Stat label="Declined" value={summary.rejected} />
            <Stat label="Deferred" value={summary.deferred} />
            <Stat label="Failed" value={summary.failed} tone={summary.failed > 0 ? "destructive" : undefined} />
          </dl>

          {Object.keys(summary.by_kind).length > 0 && (
            <div className="mb-5 border-t border-hairline pt-4">
              <p className="mb-2 text-xs font-medium uppercase tracking-wide text-text-tertiary">What Changed</p>
              <ul className="flex flex-col gap-1.5">
                {Object.entries(summary.by_kind).map(([kind, count]) => (
                  <li key={kind} className="flex items-center gap-2 text-sm text-text-primary">
                    <span className="text-positive" aria-hidden="true">✓</span>
                    {KIND_DONE_LABEL[kind] ?? kind}: {count}
                  </li>
                ))}
              </ul>
            </div>
          )}

          <div className="flex flex-wrap gap-x-4 gap-y-1 border-t border-hairline pt-4 text-xs text-text-tertiary">
            <span>Ledger recorded {summary.ledger_recorded} decision{summary.ledger_recorded === 1 ? "" : "s"}</span>
            {summary.memory_updated && <span>· Memory updated</span>}
            {summary.standing_decision_created && <span>· Standing Decision created</span>}
          </div>
        </Card>
      )}
    </div>
  );
}

function Stat({ label, value, tone }: { label: string; value: number; tone?: "destructive" }) {
  return (
    <div>
      <p className={`font-ui text-2xl font-semibold tabular-nums ${tone === "destructive" && value > 0 ? "text-destructive" : "text-text-primary"}`}>
        {value}
      </p>
      <p className="text-xs text-text-tertiary">{label}</p>
    </div>
  );
}
