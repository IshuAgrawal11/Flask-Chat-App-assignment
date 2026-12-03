# Flask-Chat-App Docker Deployment Guide

## 1. Overview & Modernization
The original `Flask-Chat-App` (created ~3 years ago) was modernized to use an up-to-date tech stack and current security best practices:
- **Dependencies (`requirements.txt`)**: Upgraded to `Flask==3.1.0`, `Flask-SocketIO==5.5.1`, `Werkzeug==3.1.3`, `gevent==24.11.1`, `gevent-websocket==0.10.1`, and `gunicorn==23.0.0`.
- **Security & Configuration (`app.py`)**:
  - Replaced `app.config['SECRET'] = "secret123"` with `app.config["SECRET_KEY"]` loaded from `SECRET_KEY` env var (falling back to `secrets.token_hex(32)`).
  - Fixed the `cros_allowed_orgins="*"` typo to `cors_allowed_origins` with configurable allowed origins via `CORS_ALLOWED_ORIGINS`.
  - Added security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`).
  - Added input validation and length limits (`MAX_MESSAGE_LENGTH = 500`) on Socket.IO messages.
  - Added a `/health` endpoint for container health checks.
- **Frontend (`templates/index.html`)**:
  - Updated Bootstrap (`5.3.3`), jQuery (`3.7.1`), and Socket.IO client (`4.8.1`).
  - Changed `io.connect("http://localhost:5000")` to `io()` so it connects dynamically to the current host/port.

## 2. Dockerfile
```dockerfile
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first for better layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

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

### Build the Docker Image
```bash
docker build -t flask-chat-app:latest ./Flask-Chat-App
```

### Run the Docker Container
```bash
docker run -d --name flask-chat-app \
  -p 5001:5000 \
  -e SECRET_KEY=$(openssl rand -hex 32) \
  -e CORS_ALLOWED_ORIGINS="http://localhost:5001,http://127.0.0.1:5001" \
  flask-chat-app:latest
```

### Verify Health Endpoint
```bash
curl -s -i http://localhost:5001/health
```

## 4. Problems Faced & Resolutions

1. **Port 5000 Already in Use on macOS**:
   - *Problem*: `docker run -p 5000:5000` failed with `bind: address already in use` because macOS AirPlay Receiver (`ControlCenter`) listens on port `5000`.
   - *Resolution*: Mapped host port `5001` to container port `5000` (`-p 5001:5000`) and updated `CORS_ALLOWED_ORIGINS` accordingly.
2. **Missing WebSocket & Production Server Dependencies**:
   - *Problem*: The original `requirements.txt` lacked `Flask-SocketIO` and a production WSGI/WebSocket server.
   - *Resolution*: Added `Flask-SocketIO==5.5.1`, `gunicorn==23.0.0`, `gevent==24.11.1`, and `gevent-websocket==0.10.1` so Gunicorn serves Socket.IO WebSockets cleanly in production.
3. **Hardcoded `localhost:5000` in Frontend & Flask Host**:
   - *Problem*: `app.py` bound to `localhost` (unreachable from outside the container) and `index.html` hardcoded `io.connect("http://localhost:5000")`.
   - *Resolution*: Bound Gunicorn to `0.0.0.0:5000` and updated `index.html` to use `io()`.
