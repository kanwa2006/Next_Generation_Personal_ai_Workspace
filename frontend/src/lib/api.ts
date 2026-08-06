// The only place fetch() is called for backend requests (docs/03 §4). Branch
// on error.code, never on error.message (docs/06 §9).
import type { ApiErrorBody } from "@/types/api";
import { getAccessToken, refreshAccessToken, setAccessToken } from "@/lib/auth";

export class ApiError extends Error {
  code: string;
  requestId: string;
  detail: Record<string, unknown> | null | undefined;

  constructor(body: ApiErrorBody["error"]) {
    super(body.message);
    this.code = body.code;
    this.requestId = body.request_id;
    this.detail = body.detail;
  }
}

interface RequestOptions {
  method?: string;
  body?: unknown;
  skipAuth?: boolean;
  skipRefreshRetry?: boolean;
}

async function rawRequest<T>(path: string, opts: RequestOptions = {}): Promise<T> {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  const token = getAccessToken();
  if (token && !opts.skipAuth) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`/api/v1${path}`, {
    method: opts.method ?? "GET",
    headers,
    credentials: "include",
    body: opts.body !== undefined ? JSON.stringify(opts.body) : undefined,
  });

  if (res.status === 204) return undefined as T;

  if (res.status === 401 && !opts.skipAuth && !opts.skipRefreshRetry) {
    const newToken = await refreshAccessToken();
    if (newToken) {
      return rawRequest<T>(path, { ...opts, skipRefreshRetry: true });
    }
    setAccessToken(null);
  }

  const json = await res.json().catch(() => null);
  if (!res.ok) {
    if (json && "error" in json) throw new ApiError((json as ApiErrorBody).error);
    throw new ApiError({ code: "UNKNOWN_ERROR", message: "Something went wrong.", request_id: "-" });
  }
  return json as T;
}

export const api = {
  get: <T>(path: string) => rawRequest<T>(path, { method: "GET" }),
  post: <T>(path: string, body?: unknown, opts: RequestOptions = {}) =>
    rawRequest<T>(path, { ...opts, method: "POST", body }),
  del: <T>(path: string) => rawRequest<T>(path, { method: "DELETE" }),
};
