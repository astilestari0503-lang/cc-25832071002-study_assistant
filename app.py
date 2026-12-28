"""Read-only public endpoints; all data mutation is via authenticated VPS SSH CLI."""
from datetime import datetime, timezone
import logging
import os

from flask import Flask, jsonify, render_template
from sqlalchemy.exc import SQLAlchemyError
from db import health_db, list_tasks

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024
app.logger.setLevel(logging.INFO)


@app.get("/")
def index():
    return render_template("index.html", app_env=os.getenv("APP_ENV", "development"))


@app.get("/health")
def health():
    """Liveness: the HTTP application process is responding."""
    return jsonify(status="ok", service="cc-m03", milestone="M05",
                   timestamp=datetime.now(timezone.utc).isoformat())


@app.get("/ready")
def ready():
    """Readiness: database network/login/SQL SELECT 1 works."""
    try:
        health_db()
    except (SQLAlchemyError, OSError, ValueError):
        app.logger.exception("database readiness check failed")
        return jsonify(status="unavailable"), 503
    return jsonify(status="ready"), 200


@app.get("/api/info")
def info():
    return jsonify(course="Cloud Computing", code="PTI 2802",
                   milestone="M05", privacy="synthetic-data-only")


@app.get("/api/tasks")
def api_tasks():
    try:
        rows = list_tasks()
        serialized = [{"id": r["id"], "title": r["title"], "done": bool(r["done"]),
                       "created_at": r["created_at"].isoformat()} for r in rows]
    except (SQLAlchemyError, OSError, ValueError):
        app.logger.exception("list tasks failed")
        return jsonify(error="data_service_unavailable"), 503
    return jsonify(count=len(serialized), items=serialized)
