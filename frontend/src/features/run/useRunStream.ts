import { useEffect } from "react";
import { useQueryClient } from "@tanstack/react-query";

import { streamRunEvents } from "@/lib/sse";
import { useRunStreamStore } from "@/stores/runStream";

export function useRunStream(runId: string | undefined) {
  const queryClient = useQueryClient();
  const reset = useRunStreamStore((s) => s.reset);
  const applyEvent = useRunStreamStore((s) => s.applyEvent);

  useEffect(() => {
    if (!runId) return;
    reset(runId);
    const controller = new AbortController();

    (async () => {
      try {
        for await (const event of streamRunEvents(runId, controller.signal)) {
          applyEvent(event.type, event.payload);
          if (["plan.ready", "action.status", "run.completed", "run.failed", "run.degraded"].includes(event.type)) {
            queryClient.invalidateQueries({ queryKey: ["run", runId] });
          }
        }
      } catch {
        // Stream dropped — GET /runs/{id} (already polled via React Query on
        // invalidation above) remains the source of truth (ADR-009).
      }
    })();

    return () => controller.abort();
  }, [runId, reset, applyEvent, queryClient]);
}
