import { useState } from "react";
import { Link } from "react-router-dom";

import { Badge } from "@/design/primitives/Badge";
import { Card } from "@/design/primitives/Card";
import { Skeleton } from "@/design/primitives/Skeleton";
import { useLogout, useMe } from "@/features/auth/useAuth";
import { useCreateRun } from "@/features/run/useRun";

import { useWorkspaceSummary } from "./useWorkspace";

const SEVERITY_TONE: Record<string, "destructive" | "caution" | "neutral"> = {
  high: "destructive",
  medium: "caution",
};

export function WorkspacePage() {
  const me = useMe();
  const logout = useLogout();
  const summary = useWorkspaceSummary();
  const createRun = useCreateRun();
  const [goal, setGoal] = useState("");

  function submitGoal(text: string) {
    if (!text.trim() || createRun.isPending) return;
    createRun.mutate(text.trim());
  }

  const sourceCounts = summary.data ? Object.entries(summary.data.source_counts) : [];

  return (
    <div className="mx-auto max-w-3xl px-6 py-10">
      <header className="mb-10 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="flex h-8 w-8 items-center justify-center rounded-control bg-accent-gradient shadow-glow">
            <span className="font-ui text-sm font-semibold text-white">P</span>
          </div>
          <span className="font-ui text-sm font-semibold tracking-tight text-text-primary">Praxis</span>
        </div>
        {me.data && (
          <div className="flex items-center gap-4 text-sm text-text-secondary">
            <span
              title="Active workspace connector"
              className="rounded-full border border-hairline bg-white/[0.03] px-3 py-1 text-xs text-text-secondary"
            >
              {me.data.workspace.label}
            </span>
            <button onClick={() => logout.mutate()} className="transition-colors duration-150 hover:text-text-primary">
              Sign out
            </button>
          </div>
        )}
      </header>

      {me.data && (
        <h1 className="animate-px-slide-up font-ui text-3xl font-semibold tracking-tight text-text-primary">
          Good to see you, <span className="bg-accent-gradient bg-clip-text text-transparent">{me.data.display_name}</span>
        </h1>
      )}

      <form onSubmit={(e) => { e.preventDefault(); submitGoal(goal); }} className="mt-7">
        <div className="group relative">
          <div className="pointer-events-none absolute -inset-px rounded-hero bg-accent-gradient opacity-0 blur-md transition-opacity duration-300 group-focus-within:opacity-40" />
          <input
            value={goal}
            onChange={(e) => setGoal(e.target.value)}
            placeholder="Tell Praxis what you want done. Not how."
            className="relative w-full rounded-hero border border-hairline bg-surface-raised px-5 py-4 text-base text-text-primary
              outline-none transition-colors duration-200 placeholder:text-text-tertiary focus:border-accent-highlight"
          />
        </div>
      </form>
      {createRun.isError && (
        <p role="alert" className="mt-2 text-sm text-destructive">
          Couldn't start that — please try again.
        </p>
      )}

      {summary.data && summary.data.in_flight.length > 0 && (
        <div className="mt-4 flex flex-col gap-2">
          {summary.data.in_flight.map((r) => (
            <Link
              key={r.run_id}
              to={`/run/${r.run_id}`}
              className="flex items-center justify-between rounded-control border border-accent/30 bg-accent/[0.06] px-4 py-2.5 text-sm transition-colors duration-150 hover:border-accent-highlight/50"
            >
              <span className="text-text-primary">{r.goal_text}</span>
              <span className="flex items-center gap-1.5 text-xs text-accent-highlight">
                <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-accent-highlight" />
                In progress
              </span>
            </Link>
          ))}
        </div>
      )}

      {summary.isLoading && (
        <div className="mt-8 flex flex-col gap-2">
          <Skeleton className="h-16 w-full" />
          <Skeleton className="h-16 w-5/6" />
        </div>
      )}

      {summary.data && summary.data.attention.length > 0 && (
        <div className="mt-10 animate-px-slide-up [animation-delay:60ms]">
          <p className="mb-3 text-xs font-medium uppercase tracking-wide text-text-tertiary">Needs you</p>
          <ul className="flex flex-col gap-2.5">
            {summary.data.attention.map((a) => (
              <li key={a.id}>
                <button
                  onClick={() => setGoal(a.suggested_goal)}
                  className="group flex w-full items-start gap-3 rounded-control border border-hairline bg-surface-raised p-4 text-left text-sm text-text-primary
                    transition-all duration-200 hover:-translate-y-0.5 hover:border-hairline-strong hover:shadow-glow"
                >
                  <Badge tone={SEVERITY_TONE[a.severity] ?? "neutral"}>{a.severity}</Badge>
                  <span className="flex-1 leading-relaxed">{a.statement}</span>
                  <span className="text-text-tertiary opacity-0 transition-opacity duration-150 group-hover:opacity-100">→</span>
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}

      {summary.data && summary.data.attention.length === 0 && (
        <p className="mt-10 text-sm text-text-secondary">Nothing needs you right now.</p>
      )}

      {summary.data && summary.data.recent.length > 0 && (
        <div className="mt-10">
          <p className="mb-3 text-xs font-medium uppercase tracking-wide text-text-tertiary">Recent activity</p>
          <div className="flex flex-col gap-2">
            {summary.data.recent.map((r) => (
              <Link
                key={r.run_id}
                to={`/run/${r.run_id}`}
                className="flex items-center justify-between rounded-control border border-hairline bg-surface-raised/60 px-4 py-3 text-sm transition-colors duration-150 hover:border-hairline-strong"
              >
                <span className="truncate text-text-primary">{r.goal_text}</span>
                <span className="ml-3 flex shrink-0 items-center gap-2 text-xs text-text-tertiary">
                  {r.approved > 0 && <span className="text-positive">{r.approved} approved</span>}
                  {r.rejected > 0 && <span className="text-destructive">{r.rejected} declined</span>}
                  {r.completed_at && (
                    <span>{new Date(r.completed_at).toLocaleDateString(undefined, { month: "short", day: "numeric" })}</span>
                  )}
                </span>
              </Link>
            ))}
          </div>
        </div>
      )}

      {sourceCounts.length > 0 && (
        <Card className="mt-10 flex flex-wrap gap-x-6 gap-y-2 bg-white/[0.02] py-4">
          {sourceCounts.map(([kind, count]) => (
            <div key={kind} className="flex items-baseline gap-1.5">
              <span className="font-ui text-sm font-semibold text-text-primary">{count}</span>
              <span className="text-xs capitalize text-text-tertiary">{kind}</span>
            </div>
          ))}
        </Card>
      )}

      <nav className="mt-10 flex gap-2 text-sm text-text-secondary">
        <Link
          to="/ledger"
          className="rounded-control border border-hairline px-3.5 py-2 transition-colors duration-150 hover:border-hairline-strong hover:text-text-primary"
        >
          Ledger
        </Link>
        <Link
          to="/memory"
          className="rounded-control border border-hairline px-3.5 py-2 transition-colors duration-150 hover:border-hairline-strong hover:text-text-primary"
        >
          Memory
        </Link>
      </nav>
    </div>
  );
}
