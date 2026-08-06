import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";

import { api } from "@/lib/api";
import { setAccessToken } from "@/lib/auth";
import type { AuthResponse, MeResponse } from "@/types/api";

export function useMe() {
  return useQuery({
    queryKey: ["me"],
    queryFn: () => api.get<MeResponse>("/auth/me"),
    retry: false,
  });
}

export function useLogin() {
  const qc = useQueryClient();
  const navigate = useNavigate();
  return useMutation({
    mutationFn: (vars: { email: string; password: string }) =>
      api.post<AuthResponse>("/auth/login", vars, { skipAuth: true }),
    onSuccess: (data) => {
      setAccessToken(data.access_token);
      qc.invalidateQueries({ queryKey: ["me"] });
      navigate("/");
    },
  });
}

export function useRegister() {
  const qc = useQueryClient();
  const navigate = useNavigate();
  return useMutation({
    mutationFn: (vars: { email: string; password: string; display_name: string }) =>
      api.post<AuthResponse>("/auth/register", vars, { skipAuth: true }),
    onSuccess: (data) => {
      setAccessToken(data.access_token);
      qc.invalidateQueries({ queryKey: ["me"] });
      navigate("/");
    },
  });
}

export function useLogout() {
  const qc = useQueryClient();
  const navigate = useNavigate();
  return useMutation({
    mutationFn: () => api.post<void>("/auth/logout"),
    onSuccess: () => {
      setAccessToken(null);
      qc.clear();
      navigate("/auth");
    },
  });
}
