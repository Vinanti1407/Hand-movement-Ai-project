"""Nova Backend Server - Flask API with WebSocket support."""

import os
import json
from pathlib import Path

from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
from flask_socketio import SocketIO, emit

from nova.backend.nova_engine import NovaEngine

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize Nova Engine
nova = NovaEngine({
    "whisper_model": os.environ.get("NOVA_WHISPER_MODEL", "base"),
    "use_whisper": os.environ.get("NOVA_USE_WHISPER", "true").lower() == "true",
    "tts_engine": os.environ.get("NOVA_TTS_ENGINE", "gtts"),
    "db_path": os.environ.get("NOVA_DB_PATH"),
})


# ──────────────────────────────────────────────────────────────
# REST API Endpoints
# ──────────────────────────────────────────────────────────────

@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "ok", "assistant": "Nova", "version": "1.0.0"})


@app.route("/api/command", methods=["POST"])
def process_command():
    """Process a text command.

    Request body: {"text": "...", "language": "en|hi|mr" (optional)}
    """
    data = request.get_json()
    if not data or "text" not in data:
        return jsonify({"error": "Missing 'text' field"}), 400

    text = data["text"]
    language = data.get("language")

    result = nova.process_text_command(text, language)

    # Convert audio_path to URL if it exists
    if result.get("audio_path"):
        result["audio_url"] = f"/api/audio/{Path(result['audio_path']).name}"

    return jsonify(result)


@app.route("/api/audio/<filename>", methods=["GET"])
def serve_audio(filename):
    """Serve generated audio files."""
    import tempfile
    audio_dir = os.environ.get("NOVA_AUDIO_DIR", tempfile.gettempdir())
    file_path = os.path.join(audio_dir, filename)
    if os.path.exists(file_path):
        return send_file(file_path, mimetype="audio/mpeg")
    return jsonify({"error": "Audio not found"}), 404


@app.route("/api/system-info", methods=["GET"])
def get_system_info():
    """Get system information."""
    return jsonify(nova.get_system_info())


@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    """Get all tasks."""
    return jsonify({"tasks": nova.get_tasks()})


@app.route("/api/tasks", methods=["POST"])
def add_task():
    """Add a new task."""
    data = request.get_json()
    if not data or "title" not in data:
        return jsonify({"error": "Missing 'title' field"}), 400
    result = nova.memory.add_task(
        title=data["title"],
        description=data.get("description", ""),
        priority=data.get("priority", "medium"),
    )
    return jsonify(result), 201


@app.route("/api/reminders", methods=["GET"])
def get_reminders():
    """Get all pending reminders."""
    return jsonify({"reminders": nova.get_reminders()})


@app.route("/api/reminders", methods=["POST"])
def add_reminder():
    """Add a new reminder."""
    data = request.get_json()
    if not data or "message" not in data:
        return jsonify({"error": "Missing 'message' field"}), 400
    result = nova.memory.add_reminder(
        message=data["message"],
        remind_at=data.get("remind_at", ""),
        language=data.get("language", "en"),
    )
    return jsonify(result), 201


@app.route("/api/activity", methods=["GET"])
def get_activity():
    """Get activity log."""
    limit = request.args.get("limit", 50, type=int)
    return jsonify({"activities": nova.get_activity_log(limit)})


@app.route("/api/suggestions", methods=["GET"])
def get_suggestions():
    """Get predictive AI suggestions."""
    return jsonify({"suggestions": nova.get_suggestions()})


@app.route("/api/preferences", methods=["GET"])
def get_preferences():
    """Get all stored preferences."""
    return jsonify({"preferences": nova.memory.get_all_preferences()})


@app.route("/api/preferences", methods=["POST"])
def store_preference():
    """Store a new preference."""
    data = request.get_json()
    if not data or "key" not in data or "value" not in data:
        return jsonify({"error": "Missing 'key' or 'value' field"}), 400
    result = nova.memory.store_preference(
        key=data["key"],
        value=data["value"],
        category=data.get("category", "general"),
    )
    return jsonify(result)


# ──────────────────────────────────────────────────────────────
# WebSocket Events
# ──────────────────────────────────────────────────────────────

@socketio.on("connect")
def handle_connect():
    """Handle WebSocket connection."""
    emit("connected", {"message": "Connected to Nova", "version": "1.0.0"})


@socketio.on("voice_command")
def handle_voice_command(data):
    """Handle voice command via WebSocket."""
    text = data.get("text", "")
    language = data.get("language")

    result = nova.process_text_command(text, language)
    if result.get("audio_path"):
        result["audio_url"] = f"/api/audio/{Path(result['audio_path']).name}"

    emit("command_response", result)


@socketio.on("check_reminders")
def handle_check_reminders():
    """Check for due reminders."""
    due_reminders = nova.check_due_reminders()
    if due_reminders:
        emit("reminder_alert", {"reminders": due_reminders})


# ──────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────

def main():
    """Run the Nova backend server."""
    host = os.environ.get("NOVA_HOST", "127.0.0.1")
    port = int(os.environ.get("NOVA_PORT", "5000"))
    debug = os.environ.get("NOVA_DEBUG", "false").lower() == "true"

    print(f"""
    ╔══════════════════════════════════════════════╗
    ║   Nova – Neural Optimized Voice Assistant    ║
    ║   Your Multilingual AI Desktop Companion     ║
    ╠══════════════════════════════════════════════╣
    ║   Server running at http://{host}:{port}      ║
    ║   Languages: English, Hindi, Marathi         ║
    ╚══════════════════════════════════════════════╝
    """)

    socketio.run(app, host=host, port=port, debug=debug)


if __name__ == "__main__":
    main()
