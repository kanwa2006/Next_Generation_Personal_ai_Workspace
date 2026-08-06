import { Link } from "react-router-dom";

import { Badge } from "@/design/primitives/Badge";
import { Skeleton } from "@/design/primitives/Skeleton";

import { useLedger } from "./useLedger";

export function LedgerPage() {
  const { data, isLoading } = useLedger();

  return (
    <div className="mx-auto max-w-3xl px-6 py-10">
      <Link to="/" className="text-sm text-text-secondary transition-colors duration-150 hover:text-text-primary">
        ← Workspace
      </Link>
      <h1 className="mb-7 mt-4 font-ui text-2xl font-semibold tracking-tight text-text-primary">Ledger</h1>

      {isLoading && (
        <div className="flex flex-col gap-3">
          <Skeleton className="h-20 w-full" />
          <Skeleton className="h-20 w-full" />
        </div>
      )}

      {data && data.items.length === 0 && (
        <div className="rounded-surface border border-hairline bg-surface-raised/50 p-6 text-sm text-text-secondary">
          Your decisions will be recorded here — permanently.
        </div>
      )}

      <ul className="flex flex-col gap-3">
        {data?.items.map((item, i) => (
          <li
            key={item.decision_id}
            style={{ animationDelay: `${Math.min(i, 8) * 40}ms` }}
            className="animate-px-slide-up rounded-surface border border-hairline bg-surface-raised p-4 shadow-elevated transition-colors duration-150 hover:border-hairline-strong"
          >
            <div className="mb-1.5 flex items-center justify-between gap-3">
              <span className="text-sm font-medium text-text-primary">{item.action_title}</span>
              <Badge tone={item.verdict === "approve" ? "positive" : item.verdict === "reject" ? "neutral" : "caution"}>
                {item.verdict}
              </Badge>
            </div>
            <p className="text-xs text-text-tertiary">{item.goal_text}</p>
            <p className="mt-1.5 text-xs text-text-tertiary">
              {new Date(item.decided_at).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" })}
              {item.execution && ` · ${item.execution.status}`}
              {item.execution?.verification && ` · ${item.execution.verification}`}
            </p>
          </li>
        ))}
      </ul>
    </div>
  );
}
