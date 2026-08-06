import { useEffect, useState } from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { RouterProvider } from "react-router-dom";

import { refreshAccessToken } from "@/lib/auth";

import { ErrorBoundary } from "./ErrorBoundary";
import { router } from "./router";

const queryClient = new QueryClient({
  defaultOptions: { queries: { retry: 1, refetchOnWindowFocus: false } },
});

export function App() {
  const [bootDone, setBootDone] = useState(false);

  useEffect(() => {
    refreshAccessToken().finally(() => setBootDone(true));
  }, []);

  if (!bootDone) return null; // sub-400ms in practice; no flash of an unauthenticated state

  return (
    <ErrorBoundary>
      <QueryClientProvider client={queryClient}>
        <RouterProvider router={router} />
      </QueryClientProvider>
    </ErrorBoundary>
  );
}
