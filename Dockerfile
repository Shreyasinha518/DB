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

# Configure Caddy to route single Render PORT to frontend files and backend API
RUN cat > Caddyfile <<EOF
:{$PORT} {
    encode gzip

    handle /_event/* {
        reverse_proxy localhost:8000
    }
    handle /ping {
        reverse_proxy localhost:8000
    }
    handle /_upload* {
        reverse_proxy localhost:8000
    }

    root * /srv
    route {
        try_files {path} {path}/ /index.html
        file_server
    }
}
EOF

EXPOSE $PORT

# Launch Caddy reverse-proxy and Reflex backend on port 8000
CMD caddy start --config Caddyfile && reflex run --env prod --backend-only
