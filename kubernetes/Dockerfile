# TE-O11y-synch - Kubernetes optimised Dockerfile
# Multi-stage build to keep the final image lean

# ─── Stage 1: build dependencies ───────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /build

# Install build deps
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt


# ─── Stage 2: final runtime image ──────────────────────────────────────────
FROM python:3.11-slim

# OCI standard labels
ARG IMAGE_VERSION=latest
ARG GIT_COMMIT=unknown
ARG BUILD_DATE=unknown

LABEL org.opencontainers.image.title="TE-O11y-synch" \
      org.opencontainers.image.description="Synchronises users between ThousandEyes and Splunk Observability" \
      org.opencontainers.image.source="https://github.com/hagen-p/TE-O11y-synch" \
      org.opencontainers.image.version="${IMAGE_VERSION}" \
      org.opencontainers.image.revision="${GIT_COMMIT}" \
      org.opencontainers.image.created="${BUILD_DATE}"

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /install /usr/local

# Copy application source
COPY src/ ./src/

# Copy default admin config (overridden in K8s via ConfigMap mount)
COPY config/ ./config/

# Kubernetes-friendly: run as non-root
RUN useradd -r -u 1000 -g root syncuser && \
    chown -R syncuser:root /app && \
    chmod -R g=u /app

USER 1000

# Python settings for container environments
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app/src

# Liveness probe: write a heartbeat file that the probe can check
HEALTHCHECK --interval=60s --timeout=10s --start-period=30s --retries=3 \
    CMD python3 -c "import os,time; f='/tmp/heartbeat'; \
        assert os.path.exists(f) and time.time()-os.path.getmtime(f)<300" \
    || exit 1

# Graceful shutdown: SIGTERM is forwarded by K8s
STOPSIGNAL SIGTERM

CMD ["python", "src/main.py"]
