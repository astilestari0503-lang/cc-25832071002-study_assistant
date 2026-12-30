"""Storage layer for Cloud Computing M05: local SQLite or managed PostgreSQL."""
from __future__ import annotations

from datetime import datetime, timezone
from functools import lru_cache
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import (
    Boolean, Column, DateTime, Integer, MetaData, String, Table, create_engine,
    delete, insert, select, update, text,
)

load_dotenv(os.environ.get("M05_ENV_FILE", "/etc/cc-m03/m05.env"), override=False)

metadata = MetaData()
tasks = Table(
    "tasks", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("title", String(160), nullable=False),
    Column("done", Boolean, nullable=False, default=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
)


def database_url() -> str:
    uri = os.environ.get("DATABASE_URL", "").strip()
    if uri:
        if uri.startswith("postgres://"):
            uri = "postgresql+psycopg://" + uri[len("postgres://"):]
        elif uri.startswith("postgresql://"):
            uri = "postgresql+psycopg://" + uri[len("postgresql://"):]
        if not uri.startswith("postgresql+psycopg://"):
            raise ValueError("DATABASE_URL harus berupa URL PostgreSQL untuk jalur managed.")
        return uri
    data_dir = Path(os.environ.get("M05_DATA_DIR", str(Path(__file__).parent / "data"))).resolve()
    data_dir.mkdir(parents=True, exist_ok=True)
    return "sqlite:///" + data_dir.joinpath("app.sqlite3").as_posix()


@lru_cache(maxsize=1)
def engine():
    uri = database_url()
    kw = {"pool_pre_ping": True, "pool_size": 1, "max_overflow": 1,
          "pool_timeout": 10, "pool_recycle": 1800}
    if uri.startswith("sqlite:"):
        kw["connect_args"] = {"timeout": 15}
    return create_engine(uri, **kw)


def initialize_schema():
    metadata.create_all(engine())


materials = Table(
    "materials", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("title", String(150), nullable=False),
    Column("url", String(500), nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
)

quiz_attempts = Table(
    "quiz_attempts", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("score", Integer, nullable=False),
    Column("correct", Integer, nullable=False),
    Column("total", Integer, nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
)


def health_db() -> bool:
    with engine().connect() as conn:
        conn.execute(text("SELECT 1")).scalar_one()
    return True


def list_tasks():
    with engine().connect() as conn:
        rows = conn.execute(select(tasks).order_by(tasks.c.id)).mappings().all()
    return [dict(row) for row in rows]


def add_task(title: str):
    title = title.strip()
    if not (1 <= len(title) <= 160):
        raise ValueError("Judul harus 1–160 karakter.")
    with engine().begin() as conn:
        conn.execute(insert(tasks).values(
            title=title, done=False, created_at=datetime.now(timezone.utc)
        ))


def set_task_done(task_id: int, value: bool):
    with engine().begin() as conn:
        result = conn.execute(update(tasks).where(tasks.c.id == task_id).values(done=value))
    return result.rowcount > 0


def remove_task(task_id: int):
    with engine().begin() as conn:
        result = conn.execute(delete(tasks).where(tasks.c.id == task_id))
    return result.rowcount > 0


def list_materials():
    with engine().connect() as conn:
        rows = conn.execute(select(materials).order_by(materials.c.id.desc())).mappings().all()
    return [dict(row) for row in rows]


def add_material(title: str, url: str):
    title = title.strip()
    url = url.strip()
    if not title or not url:
        raise ValueError("Kolom tidak boleh kosong.")
    if len(title) > 150 or len(url) > 500:
        raise ValueError("Panjang judul atau tautan melebihi batas.")
    if not (url.startswith("http://") or url.startswith("https://")):
        raise ValueError("Tautan harus diawali http:// atau https://.")
    with engine().begin() as conn:
        conn.execute(insert(materials).values(
            title=title, url=url, created_at=datetime.now(timezone.utc)
        ))


def update_material_title(material_id: int, title: str):
    title = title.strip()
    if not title:
        raise ValueError("Kolom tidak boleh kosong.")
    if len(title) > 150:
        raise ValueError("Judul maksimal 150 karakter.")
    with engine().begin() as conn:
        res = conn.execute(update(materials).where(materials.c.id == material_id).values(title=title))
    return res.rowcount > 0


def remove_material(material_id: int):
    with engine().begin() as conn:
        res = conn.execute(delete(materials).where(materials.c.id == material_id))
    return res.rowcount > 0


def add_quiz_attempt(score: int, correct: int, total: int):
    with engine().begin() as conn:
        conn.execute(insert(quiz_attempts).values(
            score=score, correct=correct, total=total, created_at=datetime.now(timezone.utc)
        ))


def list_quiz_attempts(limit: int = 50):
    with engine().connect() as conn:
        rows = conn.execute(
            select(quiz_attempts).order_by(quiz_attempts.c.id.desc()).limit(limit)
        ).mappings().all()
    return [dict(row) for row in rows]


def dashboard_stats():
    with engine().connect() as conn:
        mat_count = conn.execute(select(text("COUNT(*)")).select_from(materials)).scalar_one()
        attempt_count = conn.execute(select(text("COUNT(*)")).select_from(quiz_attempts)).scalar_one()
        avg_score = conn.execute(
            select(text("COALESCE(ROUND(AVG(score)), 0)")).select_from(quiz_attempts)
        ).scalar_one()
    return {
        "materials_count": int(mat_count),
        "attempts_count": int(attempt_count),
        "avg_score": int(avg_score),
    }
