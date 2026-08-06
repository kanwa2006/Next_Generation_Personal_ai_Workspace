// Live run stream state (docs/03 §4) — high-frequency SSE events don't belong
// in the React Query cache, so they get their own small store (ADR-010).
import { create } from "zustand";

interface OrchestrationLine {
  stage: string;
  label: string;
  status: "active" | "done";
  detail?: Record<string, unknown>;
}

interface EvidenceChip {
  itemId: string;
  kind: string;
  title: string;
}

interface RunStreamState {
  runId: string | null;
  lines: OrchestrationLine[];
  evidence: EvidenceChip[];
  degradedReason: string | null;
  planReady: boolean;
  runCompleted: boolean;
  runFailed: { code: string; message: string } | null;
  actionStatuses: Record<string, string>;
  reset: (runId: string) => void;
  applyEvent: (type: string, payload: Record<string, unknown>) => void;
}

const STAGE_LABELS: Record<string, string> = {
  interpret: "Reading your goal",
  retrieve: "Gathering context from your workspace",
  plan: "Building a plan",
  ground: "Checking every claim against its source",
  execute: "Executing approved actions",
};

export const useRunStreamStore = create<RunStreamState>((set, get) => ({
  runId: null,
  lines: [],
  evidence: [],
  degradedReason: null,
  planReady: false,
  runCompleted: false,
  runFailed: null,
  actionStatuses: {},

  reset: (runId) =>
    set({
      runId, lines: [], evidence: [], degradedReason: null,
      planReady: false, runCompleted: false, runFailed: null, actionStatuses: {},
    }),

  applyEvent: (type, payload) => {
    const state = get();
    switch (type) {
      case "stage.started": {
        const stage = String(payload.stage);
        set({ lines: [...state.lines, { stage, label: STAGE_LABELS[stage] ?? stage, status: "active" }] });
        break;
      }
      case "stage.completed": {
        const stage = String(payload.stage);
        set({
          lines: state.lines.map((l) =>
            l.stage === stage ? { ...l, status: "done", detail: payload as Record<string, unknown> } : l,
          ),
        });
        break;
      }
      case "evidence.found":
        set({
          evidence: [
            ...state.evidence,
            { itemId: String(payload.item_id), kind: String(payload.kind), title: String(payload.title) },
          ],
        });
        break;
      case "run.degraded":
        set({ degradedReason: String(payload.reason) });
        break;
      case "plan.ready":
        set({ planReady: true });
        break;
      case "action.status":
        set({
          actionStatuses: { ...state.actionStatuses, [String(payload.action_id)]: String(payload.status) },
        });
        break;
      case "run.completed":
        // The live overlay is an accelerator during execution only (ADR-009).
        // Once the run is done, REST (action.status from GET /runs/{id}) is
        // authoritative again — otherwise a stale "done" would permanently
        // shadow a later undo.
        set({ runCompleted: true, actionStatuses: {} });
        break;
      case "run.failed":
        set({ runFailed: { code: String(payload.code), message: String(payload.message) } });
        break;
      default:
        break;
    }
  },
}));
