import { createBrowserRouter } from "react-router-dom";

import { AuthPage } from "@/features/auth/AuthPage";
import { LedgerPage } from "@/features/ledger/LedgerPage";
import { MemoryPage } from "@/features/memory/MemoryPage";
import { RunPage } from "@/features/run/RunPage";
import { WorkspacePage } from "@/features/workspace/WorkspacePage";

import { ProtectedRoute } from "./ProtectedRoute";

function protect(element: React.ReactNode) {
  return <ProtectedRoute>{element}</ProtectedRoute>;
}

export const router = createBrowserRouter([
  { path: "/auth", element: <AuthPage /> },
  { path: "/", element: protect(<WorkspacePage />) },
  { path: "/run/:runId", element: protect(<RunPage />) },
  { path: "/ledger", element: protect(<LedgerPage />) },
  { path: "/memory", element: protect(<MemoryPage />) },
]);
