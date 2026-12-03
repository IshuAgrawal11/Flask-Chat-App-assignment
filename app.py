import os
import secrets
from flask import Flask, jsonify, render_template
from flask_socketio import SocketIO, send

app = Flask(__name__)

# Use environment-provided secret key; fall back to a secure random key for local dev
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

# Restrict CORS origins instead of wildcard '*'
cors_origins = os.environ.get("CORS_ALLOWED_ORIGINS", "http://localhost:5000,http://127.0.0.1:5000").split(",")
socketio = SocketIO(app, cors_allowed_origins=cors_origins)

MAX_MESSAGE_LENGTH = 500


@app.after_request
def add_security_headers(response):
    """Add standard security headers to all HTTP responses."""
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    return response


@socketio.on("message")
def handle_message(message):
    if not isinstance(message, str):
        return
    cleaned = message.strip()
    if not cleaned or cleaned == "User Connected!":
        return
    if len(cleaned) > MAX_MESSAGE_LENGTH:
        cleaned = cleaned[:MAX_MESSAGE_LENGTH]
    send(cleaned, broadcast=True)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    host = os.environ.get("FLASK_HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 5000))
    socketio.run(app, host=host, port=port, debug=False)
