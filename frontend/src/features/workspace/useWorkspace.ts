import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { SourceItemResponse, WorkspaceSummary } from "@/types/api";

export function useWorkspaceSummary() {
  return useQuery({
    queryKey: ["workspace-summary"],
    queryFn: () => api.get<WorkspaceSummary>("/workspace/summary"),
  });
}

export function useSourceItem(itemId: string | null) {
  return useQuery({
    queryKey: ["source-item", itemId],
    queryFn: () => api.get<SourceItemResponse>(`/workspace/items/${itemId}`),
    enabled: Boolean(itemId),
  });
}
