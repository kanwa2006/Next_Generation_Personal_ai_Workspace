import { useState } from "react";

import { Badge } from "@/design/primitives/Badge";
import { Button } from "@/design/primitives/Button";
import type { ActionView, RiskLevel } from "@/types/api";

const REVERSIBILITY_LABEL: Record<string, string> = {
  reversible: "Reversible",
  time_boxed: "Reversible for 30 min",
  irreversible: "Cannot be undone",
};

const STATUS_LABEL: Record<string, string> = {
  proposed: "", approved: "Approved", rejected: "Declined", deferred: "Deferred",
  executing: "Running…", done: "Done", failed: "Failed", undone: "Undone",
};

const RISK_TONE: Record<RiskLevel, "positive" | "caution" | "destructive"> = {
  low: "positive",
  medium: "caution",
  high: "destructive",
};

const RISK_LABEL: Record<RiskLevel, string> = {
  low: "Low risk",
  medium: "Medium risk",
  high: "High risk",
};

interface ActionCardProps {
  action: ActionView;
  liveStatus?: string;
  onDecision: (verdict: "approve" | "reject" | "modify" | "defer", finalPayload?: Record<string, unknown>) => void;
  onUndo: () => void;
  decisionMade: boolean;
  undoing: boolean;
}

export function ActionCard({ action, liveStatus, onDecision, onUndo, decisionMade, undoing }: ActionCardProps) {
  const [showConfidence, setShowConfidence] = useState(false);
  const [editing, setEditing] = useState(false);
  const [draftPayload, setDraftPayload] = useState(() => JSON.stringify(action.payload, null, 2));

  const effectiveStatus = liveStatus ?? action.status;
  const isTerminal = ["approved", "rejected", "deferred", "done", "failed", "undone"].includes(effectiveStatus);
  const isRunning = effectiveStatus === "executing" || effectiveStatus === "running";

  return (
    <div
      className={`rounded-surface border p-5 shadow-elevated transition-all duration-300 ${
        effectiveStatus === "rejected" ? "border-hairline bg-surface-raised/50 opacity-50" : "border-hairline bg-surface-raised"
      } ${
        effectiveStatus === "approved" || effectiveStatus === "done"
          ? "border-positive/30 shadow-[0_0_0_1px_rgba(52,200,143,0.15)]"
          : ""
      } ${isRunning ? "border-accent-highlight/40" : ""}`}
    >
      <div className="mb-2.5 flex items-start justify-between gap-3">
        <h3 className="font-ui text-[15px] font-semibold leading-snug text-text-primary">{action.title}</h3>
        <div className="flex shrink-0 gap-1.5">
          {action.suppressed_by && <Badge tone="caution">suppressed</Badge>}
          <Badge tone={RISK_TONE[action.risk_level]}>{RISK_LABEL[action.risk_level]}</Badge>
        </div>
      </div>

      <p className="mb-3 text-sm leading-relaxed text-text-secondary">{action.rationale}</p>

      <p className="mb-3.5 rounded-control border border-hairline bg-white/[0.02] px-3 py-2.5 text-sm text-text-primary">
        <span className="font-medium text-text-tertiary">Expected outcome — </span>
        {action.expected_outcome}
      </p>

      {action.suggested_draft && (
        <div className="mb-3.5 rounded-control border border-hairline bg-canvas/40 p-3">
          <p className="mb-1.5 text-xs font-medium uppercase tracking-wide text-text-tertiary">Suggested draft</p>
          <p className="whitespace-pre-wrap font-brief text-sm leading-relaxed text-text-secondary">{action.suggested_draft}</p>
        </div>
      )}

      <dl className="mb-3.5 grid grid-cols-[auto_1fr] gap-x-2.5 gap-y-1.5 text-xs text-text-tertiary">
        <dt className="text-text-tertiary">Touches</dt>
        <dd className="text-text-secondary">{action.blast_radius.touches.join(", ")}</dd>
        {action.blast_radius.preserves.length > 0 && (
          <>
            <dt className="text-text-tertiary">Leaves</dt>
            <dd className="text-text-secondary">{action.blast_radius.preserves.join(", ")}</dd>
          </>
        )}
        <dt className="text-text-tertiary">Undo</dt>
        <dd className="text-text-secondary">{REVERSIBILITY_LABEL[action.reversibility]}</dd>
      </dl>

      <button
        className="mb-3.5 text-xs text-text-secondary underline decoration-dotted underline-offset-2 transition-colors hover:text-text-primary"
        onClick={() => setShowConfidence((s) => !s)}
      >
        Confidence {Math.round(action.confidence * 100)}%
      </button>
      {showConfidence && (
        <pre className="mb-3.5 animate-px-fade-in overflow-x-auto rounded-control border border-hairline bg-canvas/60 p-2.5 text-xs text-text-tertiary">
          {JSON.stringify(action.confidence_inputs, null, 2)}
        </pre>
      )}

      {editing && (
        <textarea
          className="mb-3.5 h-32 w-full rounded-control border border-hairline bg-canvas/60 p-2.5 font-mono text-xs text-text-primary outline-none focus:border-accent-highlight"
          value={draftPayload}
          onChange={(e) => setDraftPayload(e.target.value)}
        />
      )}

      {isRunning && (
        <div className="mb-3 h-0.5 w-full overflow-hidden rounded bg-white/5" aria-label="Executing">
          <div className="h-full w-1/3 animate-px-shimmer bg-accent-gradient" />
        </div>
      )}

      {!decisionMade && !isTerminal && (
        <div className="flex flex-wrap gap-2">
          {editing ? (
            <>
              <Button
                variant="primary"
                onClick={() => {
                  try {
                    onDecision("modify", JSON.parse(draftPayload));
                    setEditing(false);
                  } catch {
                    /* invalid JSON — leave the editor open */
                  }
                }}
              >
                Save & approve
              </Button>
              <Button variant="ghost" onClick={() => setEditing(false)}>Cancel</Button>
            </>
          ) : (
            <>
              <Button variant="primary" onClick={() => onDecision("approve")}>Approve</Button>
              <Button variant="secondary" onClick={() => setEditing(true)}>Edit</Button>
              <Button variant="ghost" onClick={() => onDecision("reject")}>Reject</Button>
              <Button variant="ghost" onClick={() => onDecision("defer")}>Later</Button>
            </>
          )}
        </div>
      )}

      {(decisionMade || isTerminal) && (
        <div className="flex items-center gap-3">
          <Badge tone={effectiveStatus === "failed" ? "destructive" : effectiveStatus === "rejected" ? "neutral" : "positive"}>
            {STATUS_LABEL[effectiveStatus] ?? effectiveStatus}
          </Badge>
          {effectiveStatus === "done" && action.reversibility !== "irreversible" && (
            <button
              onClick={onUndo}
              disabled={undoing}
              className="text-xs text-accent-highlight underline decoration-dotted underline-offset-2 transition-colors hover:text-accent-glow disabled:opacity-50"
            >
              {undoing ? "Undoing…" : "Undo ⟲"}
            </button>
          )}
        </div>
      )}
    </div>
  );
}
