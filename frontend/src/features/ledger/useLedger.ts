import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { LedgerPage } from "@/types/api";

export function useLedger() {
  return useQuery({ queryKey: ["ledger"], queryFn: () => api.get<LedgerPage>("/ledger") });
}
