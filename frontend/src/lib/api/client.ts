/**
 * Typed API client — openapi-fetch instance bound to the generated schema.
 *
 * schema.d.ts is GENERATED from FastAPI's OpenAPI schema by
 * scripts/generate-api-client.sh and must never be edited by hand.
 * This file only wires the generated types to a fetch that attaches
 * the stored bearer token.
 */
import createClient from "openapi-fetch";
import type { paths } from "./schema";
import { getToken } from "@/features/authentication/token";

const fetchWithAuth: typeof fetch = (input, init) => {
  const headers = new Headers(init?.headers);
  const token = getToken();
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  return fetch(input, { ...init, headers });
};

export const api = createClient<paths>({
  baseUrl: "", // relative URLs → Next.js rewrites proxy to the backend
  fetch: fetchWithAuth,
});
