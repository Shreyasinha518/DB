#!/bin/sh
set -e

# Fail fast with a clear message if the Caddyfile is invalid
caddy validate --config /app/Caddyfile --adapter caddyfile

# Run Caddy in the background; if it dies, stop the container so Render restarts it
caddy run --config /app/Caddyfile --adapter caddyfile &
CADDY_PID=$!

reflex run --env prod --backend-only --backend-port 8000 &
REFLEX_PID=$!

# Exit as soon as either process exits
while kill -0 "$CADDY_PID" 2>/dev/null && kill -0 "$REFLEX_PID" 2>/dev/null; do
  sleep 2
done
echo "A process exited; shutting down container." >&2
kill "$CADDY_PID" "$REFLEX_PID" 2>/dev/null || true
exit 1
