"""Flask application for Cloud Computing M05 + Study Assistant MVP."""
from datetime import datetime, timezone
import logging
import calendar
import os
from zoneinfo import ZoneInfo
import secrets

from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from sqlalchemy.exc import SQLAlchemyError
from db import (
    add_material,
    add_quiz_attempt,
    dashboard_stats,
    health_db,
    initialize_schema,
    list_materials,
    list_quiz_attempts,
    list_tasks,
    remove_material,
    update_material_title,
)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024
app.secret_key = os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(24)
app.logger.setLevel(logging.INFO)

QUIZ_QUESTIONS = [
    {
        "id": "q1",
        "question": "Layanan Azure Virtual Machine termasuk model layanan cloud apa?",
        "options": {"a": "SaaS", "b": "PaaS", "c": "IaaS", "d": "FaaS"},
        "answer": "c",
    },
    {
        "id": "q2",
        "question": "Port standar untuk HTTPS adalah ...",
        "options": {"a": "21", "b": "443", "c": "80", "d": "22"},
        "answer": "b",
    },
    {
        "id": "q3",
        "question": "Fungsi utama Caddy pada arsitektur proyek ini adalah ...",
        "options": {
            "a": "Web server dan reverse proxy",
            "b": "Basis data relasional",
            "c": "Sistem operasi",
            "d": "Editor kode",
        },
        "answer": "a",
    },
    {
        "id": "q4",
        "question": "Perintah SQL untuk mengambil data dari tabel adalah ...",
        "options": {"a": "INSERT", "b": "SELECT", "c": "DELETE", "d": "DROP"},
        "answer": "b",
    },
    {
        "id": "q5",
        "question": "Untuk mencegah kebocoran rahasia di GitHub, file .env sebaiknya masuk ke ...",
        "options": {"a": "README.md", "b": ".gitignore", "c": "requirements.txt", "d": "Caddyfile"},
        "answer": "b",
    },
]

try:
    initialize_schema()
except SQLAlchemyError:
    app.logger.warning("schema init deferred until DB ready")


@app.get("/")
def index():
    tz = ZoneInfo("Asia/Jakarta")
    now = datetime.now(tz)
    month_names = [
        "", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
        "Juli", "Agustus", "September", "Oktober", "November", "Desember",
    ]
    first_weekday, days_in_month = calendar.monthrange(now.year, now.month)
    cal_data = {
        "month_label": f"{month_names[now.month]} {now.year}",
        "leading_blanks": first_weekday,
        "days_in_month": days_in_month,
        "today": now.day,
        "active_days": set(),
    }
    activity = []
    last_score = 0
    best_score = 0

    try:
        stats = dashboard_stats()
        recent_materials = list_materials()[:3]
        attempts = list_quiz_attempts(limit=50)
        if attempts:
            last_score = int(attempts[0]["score"])
            best_score = max(int(a["score"]) for a in attempts)
        for a in attempts:
            dt = a["created_at"].astimezone(tz)
            if dt.year == now.year and dt.month == now.month:
                cal_data["active_days"].add(dt.day)
            activity.append({
                "label": f"Nilai latihan {a['score']}",
                "at": dt.strftime("%d/%m %H:%M"),
                "ts": dt,
            })
        for m in list_materials()[:4]:
            dt = m["created_at"].astimezone(tz)
            if dt.year == now.year and dt.month == now.month:
                cal_data["active_days"].add(dt.day)
            activity.append({
                "label": m["title"],
                "at": dt.strftime("%d/%m %H:%M"),
                "ts": dt,
            })
        activity.sort(key=lambda x: x["ts"], reverse=True)
        activity = [{"label": x["label"], "at": x["at"]} for x in activity[:4]]
    except SQLAlchemyError:
        app.logger.exception("dashboard stats failed")
        stats = {"materials_count": 0, "attempts_count": 0, "avg_score": 0}
        recent_materials = []

    return render_template(
        "index.html",
        app_env=os.getenv("APP_ENV", "development"),
        stats=stats,
        recent_materials=recent_materials,
        questions_count=len(QUIZ_QUESTIONS),
        cal=cal_data,
        activity=activity,
        last_score=last_score,
        best_score=best_score,
    )
@app.route("/materials", methods=["GET", "POST"])
def materials_page():
    if request.method == "POST":
        action = (request.form.get("action") or "add").strip()
        try:
            if action == "add":
                title = (request.form.get("title") or "").strip()
                url = (request.form.get("url") or "").strip()
                if not title or not url:
                    flash("Kolom tidak boleh kosong.")
                else:
                    add_material(title, url)
                    flash("Materi tersimpan.")
            elif action == "update":
                mat_id = int(request.form.get("id") or "0")
                title = (request.form.get("title") or "").strip()
                if not title:
                    flash("Kolom tidak boleh kosong.")
                elif update_material_title(mat_id, title):
                    flash("Judul materi diperbarui.")
                else:
                    flash("Materi tidak ditemukan.")
            elif action == "delete":
                mat_id = int(request.form.get("id") or "0")
                if remove_material(mat_id):
                    flash("Materi dihapus.")
                else:
                    flash("Materi tidak ditemukan.")
        except (ValueError, SQLAlchemyError) as exc:
            flash(str(exc) if isinstance(exc, ValueError) else "Gagal menyimpan perubahan.")
        return redirect(url_for("materials_page"))

    try:
        q = (request.args.get("q") or "").strip().lower()
        items = list_materials()
        if q:
            items = [m for m in items if q in (m["title"] or "").lower()]
    except SQLAlchemyError:
        app.logger.exception("list materials failed")
        items = []
        flash("Database sedang tidak tersedia.")
    return render_template("materials.html", materials=items)


@app.route("/practice", methods=["GET", "POST"])
def practice_page():
    if request.method == "POST":
        total = len(QUIZ_QUESTIONS)
        correct = 0
        answered = 0
        for q in QUIZ_QUESTIONS:
            picked = (request.form.get(q["id"]) or "").strip().lower()
            if picked in q["options"]:
                answered += 1
                if picked == q["answer"]:
                    correct += 1
        if answered < total:
            flash("Jawab semua soal terlebih dahulu.")
            return redirect(url_for("practice_page"))
        score = round((correct / total) * 100)
        try:
            add_quiz_attempt(score=score, correct=correct, total=total)
            flash(f"Nilai kamu: {score} ({correct} dari {total} benar).")
        except SQLAlchemyError:
            app.logger.exception("save quiz attempt failed")
            flash("Gagal menyimpan riwayat nilai.")
        return redirect(url_for("progress_page"))

    return render_template("practice.html", questions=QUIZ_QUESTIONS)


@app.get("/progress")
def progress_page():
    try:
        attempts = list_quiz_attempts(limit=50)
    except SQLAlchemyError:
        app.logger.exception("list quiz attempts failed")
        attempts = []
        flash("Database sedang tidak tersedia.")
    return render_template("progress.html", attempts=attempts)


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
