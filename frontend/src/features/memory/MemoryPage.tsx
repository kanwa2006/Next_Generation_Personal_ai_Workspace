import { Link } from "react-router-dom";

import { Skeleton } from "@/design/primitives/Skeleton";

import { useDeleteMemory, useMemoryList, useRevokeStandingDecision } from "./useMemory";

export function MemoryPage() {
  const { data, isLoading } = useMemoryList();
  const deleteMemory = useDeleteMemory();
  const revoke = useRevokeStandingDecision();

  const isEmpty = data && data.standing_decisions.length === 0 && data.learned.length === 0;

  return (
    <div className="mx-auto max-w-3xl px-6 py-10">
      <Link to="/" className="text-sm text-text-secondary transition-colors duration-150 hover:text-text-primary">
        ← Workspace
      </Link>
      <h1 className="mb-7 mt-4 font-ui text-2xl font-semibold tracking-tight text-text-primary">Memory</h1>

      {isLoading && (
        <div className="flex flex-col gap-2.5">
          <Skeleton className="h-14 w-full" />
          <Skeleton className="h-14 w-full" />
        </div>
      )}

      {isEmpty && (
        <div className="rounded-surface border border-hairline bg-surface-raised/50 p-6 text-sm text-text-secondary">
          Praxis hasn't learned anything about you yet. It will, and you'll see all of it here.
        </div>
      )}

      {data && data.standing_decisions.length > 0 && (
        <div className="mb-9">
          <p className="mb-2.5 text-xs font-medium uppercase tracking-wide text-text-tertiary">Standing decisions</p>
          <ul className="flex flex-col gap-2">
            {data.standing_decisions.map((sd) => (
              <li
                key={sd.id}
                className="flex items-center justify-between gap-3 rounded-control border border-hairline bg-surface-raised p-3.5 transition-colors duration-150 hover:border-hairline-strong"
              >
                <span className="text-sm text-text-primary">{sd.statement}</span>
                <button
                  onClick={() => revoke.mutate(sd.id)}
                  className="shrink-0 text-xs text-destructive transition-opacity hover:underline"
                >
                  Revoke
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}

      {data && data.learned.length > 0 && (
        <div>
          <p className="mb-2.5 text-xs font-medium uppercase tracking-wide text-text-tertiary">What I've learned</p>
          <ul className="flex flex-col gap-2">
            {data.learned.map((m) => (
              <li
                key={m.id}
                className="flex items-center justify-between gap-3 rounded-control border border-hairline bg-surface-raised p-3.5 transition-colors duration-150 hover:border-hairline-strong"
              >
                <span className="text-sm text-text-primary">{m.statement}</span>
                <button
                  onClick={() => deleteMemory.mutate(m.id)}
                  className="shrink-0 text-xs text-destructive transition-opacity hover:underline"
                >
                  Delete
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
