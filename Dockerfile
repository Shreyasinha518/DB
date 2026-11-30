# Multi-stage single-container deployment for Reflex full-stack on Render
FROM python:3.11-slim

ARG PORT=10000
ENV PORT=$PORT

# Install Caddy web server (lightweight reverse proxy) and curl
RUN apt-get update -y && apt-get install -y --no-install-recommends caddy curl unzip && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy dependency definition and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy full application code
COPY . .

# Initialize Reflex and compile static frontend
RUN reflex init
RUN reflex export --frontend-only --no-zip && \
    mkdir -p /srv && \
    (mv .web/_static/* /srv/ 2>/dev/null || mv .web/build/client/* /srv/ 2>/dev/null || true)

# Caddy config + startup script live in the repo (no build-time variable expansion)
COPY Caddyfile /app/Caddyfile
COPY start.sh /app/start.sh
RUN sed -i 's/\r$//' /app/start.sh /app/Caddyfile && chmod +x /app/start.sh && \
    caddy validate --config /app/Caddyfile --adapter caddyfile
$//' /app/start.sh /app/Caddyfile && chmod +x /app/start.sh &&     caddy validate --config /app/Caddyfile --adapter caddyfile

EXPOSE $PORT

# Launch Caddy reverse-proxy and Reflex backend on port 8000
CMD ["/app/start.sh"]
