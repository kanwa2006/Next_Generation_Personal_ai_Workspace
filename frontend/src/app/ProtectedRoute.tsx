import type { ReactNode } from "react";
import { Navigate } from "react-router-dom";

import { useMe } from "@/features/auth/useAuth";
import { ApiError } from "@/lib/api";

export function ProtectedRoute({ children }: { children: ReactNode }) {
  const me = useMe();

  if (me.isLoading) return null;
  if (me.isError && me.error instanceof ApiError) return <Navigate to="/auth" replace />;

  return <>{children}</>;
}
