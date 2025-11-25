# Single-stage build: Python with Gunicorn only
FROM python:3.12-slim

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    curl \
    net-tools \
    tesseract-ocr \
    poppler-utils \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements and install Python packages
COPY build/requirements.txt .
RUN pip install --no-cache-dir --default-timeout=1000 --retries 10 -r requirements.txt && \
    pip install --no-cache-dir gunicorn

# Copy compiled Python application from build folder
COPY build/python/ ./python/

# Copy vector database from build folder
COPY build/vector_db/ ./vector_db/

# Set environment variables
ENV PYTHONPATH=/app
ENV PYTHONDONTWRITEBYTECODE=1

# Copy environment file
COPY build/.env /app/.env

# Expose port
EXPOSE 8000

# Run Gunicorn directly
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--threads", "4", "--timeout", "300", "--worker-class", "gthread", "--log-level", "debug", "--access-logfile", "-", "--error-logfile", "-", "--capture-output", "python.api:app"]
