# Flask Chat App

A real-time web chat application built with Flask and Socket.IO, containerized with a multi-stage Docker build.

## Features

- **Real-Time Messaging:** Broadcasts chat messages to all connected clients over WebSockets using Flask-SocketIO.
- **Input Validation:** Strips whitespace, ignores empty messages, and enforces a 500-character message limit.
- **Security Headers:** Sets `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, and `Permissions-Policy` on all HTTP responses.
- **Health Check Endpoint:** Exposes `GET /health` for container orchestration and readiness checks.
- **Production-Ready Container:** Runs via Gunicorn (`GeventWebSocketWorker`) as a non-root user in a `python:3.12-slim` image.

## Tech Stack & Prerequisites

- **Python:** 3.12
- **Backend:** Flask 3.1.0, Flask-SocketIO 5.5.1, Gunicorn 23.0.0, gevent 24.11.1, gevent-websocket 0.10.1
- **Frontend:** Bootstrap 5.3.3, jQuery 3.7.1, Socket.IO Client 4.8.1
- **Containerization:** Docker (optional, for containerized deployment)

## Quick Start

### Run with Docker (Recommended)

```bash
git clone git@github.com:IshuAgrawal11/Flask-Chat-App-assignment.git
cd Flask-Chat-App-assignment
docker build -t flask-chat-app:latest .
docker run -d --name flask-chat-app \
  -p 5001:5000 \
  -e SECRET_KEY=$(openssl rand -hex 32) \
  -e CORS_ALLOWED_ORIGINS="http://localhost:5001,http://127.0.0.1:5001" \
  flask-chat-app:latest
```

Open `http://localhost:5001` in your browser.

### Run Locally (Python)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Configuration

| Variable | Required | Default | Description |
| :--- | :--- | :--- | :--- |
| `SECRET_KEY` | No | Random 32-byte hex | Flask session secret key |
| `CORS_ALLOWED_ORIGINS` | No | `http://localhost:5000,http://127.0.0.1:5000` | Comma-separated allowed CORS origins |
| `FLASK_HOST` | No | `0.0.0.0` | Host interface when running `app.py` directly |
| `PORT` | No | `5000` | Port when running `app.py` directly |

## Project Structure

```text
.
├── app.py              # Flask application, Socket.IO handlers, security headers
├── requirements.txt    # Python dependencies
├── Dockerfile          # Multi-stage Docker build (builder + runtime)
├── .dockerignore       # Files excluded from Docker build context
├── DEPLOYMENT.md       # Deployment notes, commands, and troubleshooting
└── templates/
    └── index.html      # Chat room UI
```
