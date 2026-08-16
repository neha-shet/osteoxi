# Production Cloud Dockerfile for OsteoXAI Diagnostic Suite
# Compatible with Hugging Face Spaces (Docker), Render, Railway, AWS ECS, & GCP Cloud Run
FROM python:3.10-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=7860 \
    HOME=/home/user

# Install system runtime dependencies for computer vision and image processing
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgl1-mesa-glx \
    libglib2.0-0 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user (Required for Hugging Face Spaces security)
RUN useradd -m -u 1000 user
WORKDIR $HOME/app

# Copy requirements and install python packages
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application source code and pretrained weights
COPY --chown=user:user backend/ ./backend/
COPY --chown=user:user frontend/ ./frontend/
COPY --chown=user:user README.md .

# Set user permissions
USER user

# Expose standard cloud ports (7860 for Hugging Face Spaces, 8000 for local/Docker)
EXPOSE 7860 8000

# Container Healthcheck
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:${PORT:-7860}/api/cases || exit 1

# Start FastAPI application
CMD ["sh", "-c", "uvicorn backend.server:app --host 0.0.0.0 --port ${PORT:-7860}"]
