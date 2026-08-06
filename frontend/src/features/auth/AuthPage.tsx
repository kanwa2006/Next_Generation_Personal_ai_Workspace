import { useState } from "react";

import { Button } from "@/design/primitives/Button";
import { Card } from "@/design/primitives/Card";
import { Field } from "@/design/primitives/Field";
import { ApiError } from "@/lib/api";

import { useLogin, useRegister } from "./useAuth";

export function AuthPage() {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [displayName, setDisplayName] = useState("");

  const login = useLogin();
  const register = useRegister();
  const pending = mode === "login" ? login : register;

  function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (mode === "login") {
      login.mutate({ email, password });
    } else {
      register.mutate({ email, password, display_name: displayName });
    }
  }

  const error = pending.error instanceof ApiError ? pending.error.message : null;

  return (
    <div className="flex min-h-screen items-center justify-center px-4">
      <Card glass className="w-full max-w-sm animate-px-scale-in border-hairline-strong/60 p-8">
        <div className="mb-7 flex flex-col items-center text-center">
          <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-control bg-accent-gradient shadow-glow">
            <span className="font-ui text-lg font-semibold text-white">P</span>
          </div>
          <h1 className="font-ui text-xl font-semibold tracking-tight text-text-primary">Praxis</h1>
          <p className="mt-1.5 text-sm text-text-secondary">
            {mode === "login" ? "Sign in to your workspace." : "Create your workspace."}
          </p>
        </div>
        <form onSubmit={onSubmit} className="flex flex-col gap-4">
          {mode === "register" && (
            <Field
              label="Name"
              name="display_name"
              value={displayName}
              onChange={(e) => setDisplayName(e.target.value)}
              required
            />
          )}
          <Field
            label="Email"
            name="email"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
          <Field
            label="Password"
            name="password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            minLength={mode === "register" ? 10 : undefined}
            required
          />
          {error && (
            <p role="alert" className="text-sm text-destructive">
              {error}
            </p>
          )}
          <Button type="submit" variant="primary" disabled={pending.isPending} className="mt-1">
            {pending.isPending ? "One moment…" : mode === "login" ? "Sign in" : "Create workspace"}
          </Button>
        </form>
        <button
          type="button"
          className="mt-5 text-sm text-text-secondary transition-colors duration-150 hover:text-text-primary"
          onClick={() => setMode(mode === "login" ? "register" : "login")}
        >
          {mode === "login" ? "New here? Create a workspace" : "Already have a workspace? Sign in"}
        </button>
      </Card>
    </div>
  );
}
