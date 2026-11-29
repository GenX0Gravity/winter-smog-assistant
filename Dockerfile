# =====================================================================
# Production Dockerfile for Winter Smog Assistant
# Optimized for Google Cloud Run, AWS App Runner, or Kubernetes
# =====================================================================

FROM python:3.11-slim as base

# Set environment variables for production performance
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PORT=8000

# Install minimal OS dependencies for health check
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Create unprivileged application user
RUN groupadd -r appgroup && useradd -r -g appgroup -d /app appuser

# Install Python package dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application source code and skills
COPY src/ /app/src/
COPY .agents/ /app/.agents/
COPY GEMINI.md /app/GEMINI.md

# Ensure runtime directory for SQLite database with write permissions
RUN mkdir -p /app/src/data && \
    chown -R appuser:appgroup /app

# Switch to non-root user
USER appuser

# Expose dynamic runtime port
EXPOSE 8000

# Container health readiness check
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:${PORT:-8000}/health || exit 1

# Start production server binding to dynamic PORT
CMD ["sh", "-c", "exec uvicorn src.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
