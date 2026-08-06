import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { MemoryListResponse } from "@/types/api";

export function useMemoryList() {
  return useQuery({ queryKey: ["memory"], queryFn: () => api.get<MemoryListResponse>("/memory") });
}

export function useRespondToOffer() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (vars: { offerId: string; accept: boolean }) =>
      api.post("/memory/standing-decisions", { offer_id: vars.offerId, accept: vars.accept }),
    onSuccess: (_data, vars) => {
      qc.invalidateQueries({ queryKey: ["memory"] });
      qc.invalidateQueries({ queryKey: ["run", vars.offerId] });
    },
  });
}

export function useDeleteMemory() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (memoryId: string) => api.del(`/memory/${memoryId}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["memory"] }),
  });
}

export function useRevokeStandingDecision() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.del(`/memory/standing-decisions/${id}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["memory"] }),
  });
}
