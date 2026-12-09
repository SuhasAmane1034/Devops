# Production-ready, lightweight Dockerfile for DevOpsHub
FROM python:3.12-slim

# Prevent Python from writing .pyc files and enable unbuffered logging
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=5000 \
    APP_ENV=production \
    APP_VERSION=1.0.0 \
    RUNNING_IN_DOCKER=true \
    DATABASE_PATH=/app/data/devopshub.db

WORKDIR /app

# Install Python dependencies in a dedicated cached layer
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copy only runtime application files
COPY app/ ./app/
COPY run.py .

# Create non-root user and persistent SQLite data directory
RUN groupadd --system appgroup \
    && useradd --system --gid appgroup --create-home appuser \
    && mkdir -p /app/data /app/instance \
    && chown -R appuser:appgroup /app

USER appuser

EXPOSE 5000

# Container-level health check using stdlib Python (no curl required)
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/api/health', timeout=3)" || exit 1

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--threads", "4", "--access-logfile", "-", "--error-logfile", "-", "run:app"]
