"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api/client";
import { clearToken, getToken, setToken } from "./token";

/** User shape from the generated OpenAPI schema. */
export type User = import("@/lib/api/schema").components["schemas"]["UserOut"];

function messageFrom(error: unknown, fallback: string): string {
  if (error && typeof error === "object" && "detail" in error) {
    const detail = (error as { detail: unknown }).detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      const parts = detail
        .map((item) =>
          item && typeof item === "object" && "msg" in item
            ? String((item as { msg: unknown }).msg)
            : null,
        )
        .filter((m): m is string => Boolean(m));
      if (parts.length > 0) return parts.join("; ");
    }
  }
  return fallback;
}

/**
 * Authentication state and actions for the current browser session.
 * Validates any stored token against GET /api/auth/me on mount.
 */
export function useAuth() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    let cancelled = false;
    (async () => {
      if (!getToken()) {
        if (!cancelled) setLoading(false);
        return;
      }
      const { data, error } = await api.GET("/api/auth/me");
      if (cancelled) return;
      if (data) {
        setUser(data);
      } else {
        if (error) console.warn("Session invalid, clearing token");
        clearToken();
        setUser(null);
      }
      setLoading(false);
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const { data, error } = await api.POST("/api/auth/login", {
      body: { email, password },
    });
    if (error || !data) {
      return { ok: false as const, message: messageFrom(error, "Sign in failed") };
    }
    setToken(data.access_token);
    setUser(data.user);
    return { ok: true as const };
  }, []);

  const register = useCallback(async (email: string, password: string) => {
    const { data, error } = await api.POST("/api/auth/register", {
      body: { email, password },
    });
    if (error || !data) {
      return {
        ok: false as const,
        message: messageFrom(error, "Registration failed"),
      };
    }
    // Auto sign-in after successful registration.
    return login(email, password);
  }, [login]);

  const logout = useCallback(() => {
    clearToken();
    setUser(null);
    router.push("/login");
  }, [router]);

  return { user, loading, login, register, logout };
}
