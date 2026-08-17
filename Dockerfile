# Production Cloud Dockerfile for OsteoXAI Diagnostic Suite
# Built for Render (Docker Web Service), Railway, AWS ECS, GCP Cloud Run & Local Docker
FROM python:3.10-slim

# Set environment variables for headless execution and cache locations
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8000 \
    MPLCONFIGDIR=/tmp/matplotlib \
    TORCH_HOME=/tmp/torch

WORKDIR /app

# Install system runtime dependencies for computer vision and image processing
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgl1 \
    libglib2.0-0 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install lightweight CPU python packages
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application backend, frontend, and pretrained weights
COPY backend/ ./backend/
COPY frontend/ ./frontend/
COPY README.md .

# Expose standard cloud ports
EXPOSE 8000 10000

# Container Healthcheck probing the dedicated lightweight /health endpoint
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:${PORT:-8000}/health || exit 1

# Start FastAPI application bound to Render's dynamic PORT environment variable
CMD ["sh", "-c", "uvicorn backend.server:app --host 0.0.0.0 --port ${PORT:-8000}"]
