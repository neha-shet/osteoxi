# Production Cloud Dockerfile for OsteoXAI Diagnostic Suite
# Built for Render (Docker Web Service), Railway, AWS ECS, GCP Cloud Run & Local Docker
FROM python:3.10-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8000 \
    HOME=/home/appuser

WORKDIR $HOME/app

# Install system runtime dependencies for computer vision and image processing
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgl1-mesa-glx \
    libglib2.0-0 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user for cloud container security
RUN useradd -m -u 1000 appuser

# Copy requirements and install python packages
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application backend, frontend, and pretrained weights
COPY --chown=appuser:appuser backend/ ./backend/
COPY --chown=appuser:appuser frontend/ ./frontend/
COPY --chown=appuser:appuser README.md .

# Switch to non-root user
USER appuser

# Expose standard cloud ports (8000 default, 10000 Render standard)
EXPOSE 8000 10000

# Container Healthcheck probing the dedicated lightweight /health endpoint
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:${PORT:-8000}/health || exit 1

# Start FastAPI application bound to Render's dynamic PORT environment variable
CMD ["sh", "-c", "uvicorn backend.server:app --host 0.0.0.0 --port ${PORT:-8000}"]
