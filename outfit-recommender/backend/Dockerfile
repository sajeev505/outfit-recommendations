# =============================================================================
# OUTFIT RECOMMENDER - BACKEND DOCKERFILE
# =============================================================================
# Multi-stage build for optimized production image
# Base: Python 3.11 slim
# Final size: ~200MB
# =============================================================================

# -----------------------------------------------------------------------------
# STAGE 1: Builder - Install dependencies
# -----------------------------------------------------------------------------
FROM python:3.11-slim as builder

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for layer caching
COPY requirements.txt .

# Create virtual environment and install dependencies
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# -----------------------------------------------------------------------------
# STAGE 2: Production - Minimal runtime image
# -----------------------------------------------------------------------------
FROM python:3.11-slim as production

# Labels
LABEL maintainer="Culture Circle <dev@culturecircle.com>" \
    version="1.0.0" \
    description="Outfit Recommender Backend API"

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONFAULTHANDLER=1 \
    # Application settings
    APP_HOME=/app \
    APP_USER=appuser \
    APP_GROUP=appgroup \
    # Default configuration
    HOST=0.0.0.0 \
    PORT=8000 \
    LOG_LEVEL=info \
    # AI defaults
    AI_PROVIDER=template \
    AI_TIMEOUT=2.0 \
    AI_DAILY_BUDGET=10.0

# Create non-root user for security
RUN groupadd --gid 1000 ${APP_GROUP} && \
    useradd --uid 1000 --gid ${APP_GROUP} --shell /bin/bash --create-home ${APP_USER}

WORKDIR ${APP_HOME}

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy application code
COPY --chown=${APP_USER}:${APP_GROUP} . .

# Create necessary directories
RUN mkdir -p /app/logs /app/data && \
    chown -R ${APP_USER}:${APP_GROUP} /app

# Switch to non-root user
USER ${APP_USER}

# Expose port
EXPOSE ${PORT}

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl --fail http://localhost:${PORT}/api/v1/health || exit 1

# Default command
CMD ["sh", "-c", "uvicorn main:app --host ${HOST} --port ${PORT} --workers 2 --log-level ${LOG_LEVEL}"]

# -----------------------------------------------------------------------------
# STAGE 3: Development - With dev tools
# -----------------------------------------------------------------------------
FROM production as development

USER root

# Install development dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    vim \
    && rm -rf /var/lib/apt/lists/*

# Install development Python packages
RUN pip install \
    pytest \
    pytest-cov \
    pytest-asyncio \
    httpx \
    watchfiles

USER ${APP_USER}

# Development command with hot reload
CMD ["sh", "-c", "uvicorn main:app --host ${HOST} --port ${PORT} --reload --log-level debug"]
