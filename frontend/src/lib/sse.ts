// SSE over fetch + ReadableStream (ADR-009) — never EventSource, so the
// Authorization header works normally and no token ever appears in a URL.
import { getAccessToken } from "@/lib/auth";
import type { RunEventType, RunStreamEvent } from "@/types/api";

function parseFrame(raw: string): RunStreamEvent | null {
  let type: string | null = null;
  let data = "";
  for (const line of raw.split("\n")) {
    if (line.startsWith("event:")) type = line.slice(6).trim();
    else if (line.startsWith("data:")) data += line.slice(5).trim();
  }
  if (!type) return null;
  try {
    return { type: type as RunEventType, payload: JSON.parse(data || "{}") };
  } catch {
    return null;
  }
}

export async function* streamRunEvents(
  runId: string,
  signal: AbortSignal,
  fromSeq = 0,
): AsyncGenerator<RunStreamEvent> {
  const token = getAccessToken();
  const res = await fetch(`/api/v1/runs/${runId}/stream?from_seq=${fromSeq}`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
    credentials: "include",
    signal,
  });
  if (!res.ok || !res.body) return;

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const frames = buffer.split("\n\n");
      buffer = frames.pop() ?? "";
      for (const frame of frames) {
        const event = parseFrame(frame);
        if (event) yield event;
      }
    }
  } finally {
    reader.releaseLock();
  }
}
