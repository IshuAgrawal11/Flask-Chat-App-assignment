# Deployment Guide

## 1. Modernization Summary

The original `Flask-Chat-App` was updated for current Python/Flask versions and security best practices:

- **Dependencies ([requirements.txt](./requirements.txt)):** Upgraded to `Flask==3.1.0`, `Flask-SocketIO==5.5.1`, `Werkzeug==3.1.3`, `gevent==24.11.1`, `gevent-websocket==0.10.1`, and `gunicorn==23.0.0`.
- **Backend ([app.py](./app.py)):**
  - Replaced hardcoded `SECRET` with `SECRET_KEY` from the environment (`secrets.token_hex(32)` fallback).
  - Fixed `cros_allowed_orgins` typo to `cors_allowed_origins` with configurable `CORS_ALLOWED_ORIGINS`.
  - Added `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, and `Permissions-Policy` headers.
  - Added message validation (`MAX_MESSAGE_LENGTH = 500`) and a `/health` endpoint.
- **Frontend ([templates/index.html](./templates/index.html)):** Updated Bootstrap (`5.3.3`), jQuery (`3.7.1`), and Socket.IO (`4.8.1`), and changed `io.connect("http://localhost:5000")` to `io()`.

## 2. Multi-Stage Dockerfile

```dockerfile
# Stage 1: Builder
FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /build

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Stage 2: Runtime
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Copy application code
COPY app.py .
COPY templates/ ./templates/

# Create and switch to a non-root user
RUN adduser --disabled-password --gecos "" appuser && \
    chown -R appuser:appuser /app
USER appuser

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

CMD ["gunicorn", "--worker-class", "geventwebsocket.gunicorn.workers.GeventWebSocketWorker", "-w", "1", "--bind", "0.0.0.0:5000", "app:app"]
```

## 3. Commands Used

```bash
# Build the image
docker build -t flask-chat-app:latest .

# Run the container
docker run -d --name flask-chat-app \
  -p 5001:5000 \
  -e SECRET_KEY=$(openssl rand -hex 32) \
  -e CORS_ALLOWED_ORIGINS="http://localhost:5001,http://127.0.0.1:5001" \
  flask-chat-app:latest

# Verify health endpoint
curl -s -i http://localhost:5001/health
```

## 4. Problems Faced & Resolutions

- **Port 5000 in use on macOS:** `docker run -p 5000:5000` failed because macOS AirPlay Receiver uses port `5000`. Mapped host port `5001` to container port `5000` (`-p 5001:5000`) and updated `CORS_ALLOWED_ORIGINS`.
- **Missing WebSocket server in `requirements.txt`:** Added `Flask-SocketIO`, `gunicorn`, `gevent`, and `gevent-websocket` so Gunicorn serves Socket.IO WebSockets in production.
- **Hardcoded `localhost:5000`:** Bound Gunicorn to `0.0.0.0:5000` and updated `index.html` to use `io()`.
