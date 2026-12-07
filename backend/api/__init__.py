from flask import Blueprint, current_app, jsonify, request
from backend.services.contracts import Services

api = Blueprint("api", __name__, url_prefix="/api")


def services() -> Services:
    return current_app.extensions["sp_one"]


@api.get("/health")
def health():
    with current_app.extensions["database"].connect() as db:
        version = db.execute("PRAGMA user_version").fetchone()[0]
    return jsonify(status="ok", schema=version)


@api.get("/system")
def system():
    return jsonify(services().system.status())


@api.patch("/system/<key>")
def configure(key):
    payload = request.get_json()
    if not isinstance(payload, dict) or "value" not in payload:
        return jsonify(error="Expected a value"), 400
    try:
        services().system.configure(key, payload["value"])
    except ValueError as error:
        return jsonify(error=str(error)), 400
    return system()
