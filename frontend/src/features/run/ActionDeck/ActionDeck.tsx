import { useState } from "react";

import { Button } from "@/design/primitives/Button";
import { useRecordDecisions, useUndoAction } from "@/features/run/useRun";
import { useRunStreamStore } from "@/stores/runStream";
import { ApiError } from "@/lib/api";
import type { ActionView } from "@/types/api";

import { ActionCard } from "./ActionCard";

const DECIDED_STATUSES = new Set(["approved", "rejected", "deferred", "done", "failed", "undone"]);

function errorMessage(error: unknown): string | null {
  if (!error) return null;
  if (error instanceof ApiError) return error.message;
  return "Something went wrong. Please try again.";
}

export function ActionDeck({ runId, actions }: { runId: string; actions: ActionView[] }) {
  const recordDecisions = useRecordDecisions(runId);
  const undo = useUndoAction(runId);
  const [undoingId, setUndoingId] = useState<string | null>(null);
  const actionStatuses = useRunStreamStore((s) => s.actionStatuses);

  const undecided = actions.filter((a) => !DECIDED_STATUSES.has(a.status));
  const bulkable = undecided.filter((a) => a.reversibility !== "irreversible");
  const needsIndividual = undecided.filter((a) => a.reversibility === "irreversible");

  const error = errorMessage(recordDecisions.error) ?? errorMessage(undo.error);

  return (
    <div className="flex flex-col gap-4">
      {error && (
        <div role="alert" className="rounded-control border border-destructive/30 bg-destructive/10 p-3 text-sm text-text-primary">
          {error}
        </div>
      )}

      {actions.map((action, i) => (
        <div key={action.id} className="animate-px-slide-up" style={{ animationDelay: `${i * 50}ms` }}>
          <ActionCard
            action={action}
            liveStatus={actionStatuses[action.id]}
            decisionMade={DECIDED_STATUSES.has(action.status)}
            undoing={undoingId === action.id && undo.isPending}
            onDecision={(verdict, finalPayload) =>
              recordDecisions.mutate([{ action_id: action.id, verdict, final_payload: finalPayload ?? null }])
            }
            onUndo={() => {
              setUndoingId(action.id);
              undo.mutate(action.id);
            }}
          />
        </div>
      ))}

      {bulkable.length > 1 && (
        <div className="flex items-center justify-between border-t border-hairline pt-4">
          <Button
            variant="primary"
            onClick={() => recordDecisions.mutate(bulkable.map((a) => ({ action_id: a.id, verdict: "approve" as const })))}
          >
            Approve all reversible
          </Button>
          {needsIndividual.length > 0 && (
            <span className="text-xs text-text-tertiary">
              {needsIndividual.length} action{needsIndividual.length > 1 ? "s" : ""} need{needsIndividual.length === 1 ? "s" : ""} you individually
            </span>
          )}
        </div>
      )}
    </div>
  );
}
