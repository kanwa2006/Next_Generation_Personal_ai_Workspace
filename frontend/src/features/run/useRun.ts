import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";

import { api } from "@/lib/api";
import type {
  CreateRunResponse, DecisionInput, ExecuteResponse,
  RecordDecisionsResponse, RunDetailResponse, UndoResponse,
} from "@/types/api";

export function useCreateRun() {
  const navigate = useNavigate();
  return useMutation({
    mutationFn: (goal_text: string) => api.post<CreateRunResponse>("/runs", { goal_text }),
    onSuccess: (data) => navigate(`/run/${data.run_id}`),
  });
}

export function useRun(runId: string | undefined) {
  return useQuery({
    queryKey: ["run", runId],
    queryFn: () => api.get<RunDetailResponse>(`/runs/${runId}`),
    enabled: Boolean(runId),
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      return status === "running" ? 1000 : false; // fallback poll if the stream hasn't caught up yet
    },
  });
}

export function useRecordDecisions(runId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (decisions: DecisionInput[]) =>
      api.post<RecordDecisionsResponse>(`/runs/${runId}/decisions`, { decisions }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["run", runId] }),
  });
}

export function useExecuteRun(runId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (action_ids?: string[]) =>
      api.post<ExecuteResponse>(`/runs/${runId}/execute`, { action_ids: action_ids ?? null }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["run", runId] }),
  });
}

export function useUndoAction(runId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (actionId: string) => api.post<UndoResponse>(`/runs/${runId}/actions/${actionId}/undo`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["run", runId] }),
  });
}

export function useCancelRun(runId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.post(`/runs/${runId}/cancel`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["run", runId] }),
  });
}
