"""
Events Controller - handles HTTP requests for user sessions and events
Using Flask Blueprint for clean routing
"""
from flask import Blueprint, request, jsonify, render_template
from services.ingestion_service import IngestionService

api_bp = Blueprint('events', __name__)

@api_bp.route("/")
def index():
    return render_template("index.html")

@api_bp.route("/sessions", methods=["POST"])
def create_session():
    data = request.get_json(silent=True)
    
    if not data:
        return jsonify({"ok": False, "error": "Invalid JSON payload"}), 400
    
    svc = IngestionService()
    try:
        res = svc.create_session(data)
        return jsonify(res), 201
    except Exception as e:
        print(f"Error creating session: {e}")
        return jsonify({"ok": False, "error": str(e)}), 400

@api_bp.route("/events", methods=["POST"])
def record_event():
    data = request.get_json(silent=True)
    
    if not data:
        return jsonify({"ok": False, "error": "Invalid JSON payload"}), 400
       
    svc = IngestionService()
    try:
        res = svc.record_event(data)
        return jsonify(res), 201
    except Exception as e:
        print(f"Error recording event: {e}")
        return jsonify({"ok": False, "error": str(e)}), 400

@api_bp.route("/sessions/<session_id>", methods=["GET"])
def get_session_events(session_id):
    if not session_id:
        return jsonify({"ok": False, "error": "sessionId is required"}), 400
    
    svc = IngestionService()
    try:
        events = svc.get_session_events(session_id)
        return jsonify({"ok": True, "events": events, "count": len(events)}), 200
    except Exception as e:
        print(f"Error retrieving events: {e}")
        return jsonify({"ok": False, "error": str(e)}), 400

@api_bp.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@api_bp.route("/analytics", methods=["GET"])
def analytics():
    svc = IngestionService()
    try:
        results = svc.get_analytics()
        return jsonify({"ok": True, "data": results}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400

