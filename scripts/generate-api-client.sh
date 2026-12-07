#!/usr/bin/env bash
# Regenerates the TypeScript API client from FastAPI's OpenAPI schema.
# The backend must be running (default: http://127.0.0.1:8000).
# Output: frontend/src/lib/api/schema.d.ts — never hand-edit it.
set -euo pipefail

BACKEND_URL="${BACKEND_URL:-http://127.0.0.1:8000}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_DIR="$ROOT/frontend/src/lib/api"
TMP_SCHEMA="$(mktemp)"

cleanup() { rm -f "$TMP_SCHEMA"; }
trap cleanup EXIT

mkdir -p "$OUT_DIR"

echo "Fetching OpenAPI schema from $BACKEND_URL/openapi.json ..."
curl -sf "$BACKEND_URL/openapi.json" -o "$TMP_SCHEMA"

echo "Generating $OUT_DIR/schema.d.ts ..."
npx --yes openapi-typescript "$TMP_SCHEMA" -o "$OUT_DIR/schema.d.ts"

echo "Done. Commit the regenerated schema.d.ts."
