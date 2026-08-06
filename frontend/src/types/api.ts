// GENERATED shape from docs/06-API-CONTRACTS.md and backend/app/schemas/*.py.
// Hand-editing fails scripts/verify.py rule 10 — keep in sync with the backend.

export interface UserResponse {
  id: string;
  email: string;
  display_name: string;
}

export interface WorkspaceInfo {
  connector: string;
  label: string;
}

export interface MeResponse extends UserResponse {
  workspace: WorkspaceInfo;
}

export interface AuthResponse {
  user: UserResponse;
  access_token: string;
  expires_in: number;
}

export interface ApiErrorBody {
  error: {
    code: string;
    message: string;
    detail?: Record<string, unknown> | null;
    request_id: string;
  };
}

// -- workspace ---------------------------------------------------------
export interface AttentionItem {
  id: string;
  severity: string;
  statement: string;
  entity_ids: string[];
  suggested_goal: string;
}

export interface InFlightRun {
  run_id: string;
  goal_text: string;
  stage: string;
}

export interface RecentRun {
  run_id: string;
  goal_text: string;
  completed_at: string | null;
  approved: number;
  rejected: number;
}

export interface WorkspaceSummary {
  greeting_name: string;
  attention: AttentionItem[];
  in_flight: InFlightRun[];
  recent: RecentRun[];
  source_counts: Record<string, number>;
}

export interface SourceItemResponse {
  id: string;
  kind: string;
  title: string;
  body: string | null;
  participants: Record<string, unknown>[];
  occurred_at: string;
  thread_key: string | null;
}

// -- runs ----------------------------------------------------------------
export interface CreateRunResponse {
  run_id: string;
  status: string;
  stage: string;
  created_at: string;
}

export interface ClaimCitationView {
  source_item_id: string;
  kind: string;
  title: string;
  excerpt: string | null;
}

export interface ClaimView {
  id: string;
  seq: number;
  text: string;
  status: "verified" | "unverified";
  citations: ClaimCitationView[];
}

export interface BriefView {
  executive_summary: string;
  key_insights: string[];
  suggested_priorities: string[];
  recommendations: string[];
  open_questions: string[];
  claims: ClaimView[];
  assumptions: string[];
  risks: string[];
  reading_seconds: number;
}

export interface RelatedItemView {
  source_item_id: string;
  kind: string;
  title: string;
  excerpt: string | null;
}

export interface ActionEvidenceView {
  source_item_id: string;
  excerpt: string | null;
}

export type Reversibility = "reversible" | "time_boxed" | "irreversible";
export type ActionStatus =
  | "proposed" | "approved" | "rejected" | "deferred"
  | "executing" | "done" | "failed" | "undone";
export type RiskLevel = "low" | "medium" | "high";

export interface ActionView {
  id: string;
  seq: number;
  kind: string;
  title: string;
  rationale: string;
  payload: Record<string, unknown>;
  reversibility: Reversibility;
  blast_radius: { touches: string[]; preserves: string[] };
  confidence: number;
  confidence_inputs: Record<string, unknown>;
  evidence: ActionEvidenceView[];
  status: ActionStatus;
  suppressed_by: string | null;
  expected_outcome: string;
  risk_level: RiskLevel;
  suggested_draft: string | null;
}

export interface ExecutionSummaryView {
  done: number;
  rejected: number;
  deferred: number;
  failed: number;
  undone: number;
  by_kind: Record<string, number>;
  memory_updated: boolean;
  standing_decision_created: boolean;
  ledger_recorded: number;
}

export type RunStatus =
  | "running" | "awaiting_approval" | "executing"
  | "done" | "closed" | "failed" | "degraded";

export interface RunDetailResponse {
  run_id: string;
  goal_text: string;
  stage: string;
  status: RunStatus;
  structured_goal: Record<string, unknown> | null;
  brief: BriefView | null;
  related_items: Record<string, RelatedItemView[]>;
  actions: ActionView[];
  suppressed_notice: string | null;
  learn_offer: { statement: string; applies_to_kind: string; evidence_count: number } | null;
  execution_summary: ExecutionSummaryView | null;
  failure_code: string | null;
  failure_message: string | null;
  created_at: string;
  completed_at: string | null;
}

export interface RunSummary {
  run_id: string;
  goal_text: string;
  stage: string;
  status: string;
  created_at: string;
}

export type Verdict = "approve" | "reject" | "modify" | "defer";

export interface DecisionInput {
  action_id: string;
  verdict: Verdict;
  reason_chip?: string | null;
  final_payload?: Record<string, unknown> | null;
}

export interface RecordDecisionsResponse {
  recorded: number;
  approved: number;
  run_status: string;
}

export interface ExecuteResponse {
  run_id: string;
  status: string;
  queued: number;
}

export interface UndoResponse {
  action_id: string;
  status: string;
  undone_at: string;
}

// -- memory / ledger -------------------------------------------------------
export interface StandingDecisionResponse {
  id: string;
  statement: string;
  applies_to_kind: string;
  effect: string;
  source_run_id: string | null;
  evidence_count: number;
  created_at: string;
}

export interface MemoryResponse {
  id: string;
  kind: string;
  statement: string;
  source_run_id: string | null;
  confidence: number;
  created_at: string;
}

export interface MemoryListResponse {
  standing_decisions: StandingDecisionResponse[];
  learned: MemoryResponse[];
}

export interface LedgerItem {
  decision_id: string;
  run_id: string;
  goal_text: string;
  action_title: string;
  verdict: string;
  decided_at: string;
  execution: { status: string; verification: string | null; undo_available_until: string | null } | null;
  evidence_snapshot: { kind: string; title: string; excerpt: string | null }[];
}

export interface LedgerPage {
  items: LedgerItem[];
  next_cursor: string | null;
}

// -- SSE stream events ----------------------------------------------------
export type RunEventType =
  | "stage.started" | "stage.progress" | "stage.completed"
  | "evidence.found" | "plan.ready" | "action.status"
  | "run.degraded" | "run.failed" | "run.completed" | "heartbeat";

export interface RunStreamEvent {
  type: RunEventType;
  payload: Record<string, unknown>;
}
