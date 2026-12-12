import json
import os
import sqlite3
from datetime import datetime


DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voltcare.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                created_at TEXT NOT NULL,
                device_label TEXT NOT NULL,
                temperature REAL NOT NULL,
                battery_age REAL NOT NULL,
                usage_intensity REAL NOT NULL,
                charging_cycles REAL NOT NULL,
                output_value REAL NOT NULL,
                category TEXT NOT NULL,
                result_json TEXT NOT NULL
            )
            """
        )
        columns = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(analyses)").fetchall()
        }
        if "session_id" not in columns:
            conn.execute(
                "ALTER TABLE analyses ADD COLUMN session_id TEXT NOT NULL DEFAULT ''"
            )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_analyses_session ON analyses(session_id, id DESC)"
        )
        conn.commit()


def save_analysis(session_id, device_label, result):
    label = (device_label or "").strip() or "Smartphone Uji"
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    inputs = result["inputs"]

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO analyses (
                session_id,
                created_at,
                device_label,
                temperature,
                battery_age,
                usage_intensity,
                charging_cycles,
                output_value,
                category,
                result_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session_id,
                created_at,
                label,
                inputs["temperature"],
                inputs["battery_age"],
                inputs["usage_intensity"],
                inputs["charging_cycles"],
                result["output_value"],
                result["category"],
                json.dumps(result),
            ),
        )
        conn.commit()
        return cursor.lastrowid


def _row_to_record(row):
    data = dict(row)
    data["result"] = json.loads(data.pop("result_json"))
    return data


def list_analyses(session_id, limit=50, category=None):
    with get_connection() as conn:
        if category and category in ("Rendah", "Sedang", "Tinggi"):
            rows = conn.execute(
                "SELECT * FROM analyses WHERE session_id = ? AND category = ? ORDER BY id DESC LIMIT ?",
                (session_id, category, limit),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM analyses WHERE session_id = ? ORDER BY id DESC LIMIT ?",
                (session_id, limit),
            ).fetchall()
    return [_row_to_record(row) for row in rows]


def get_analysis(session_id, analysis_id):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM analyses WHERE id = ? AND session_id = ?",
            (analysis_id, session_id),
        ).fetchone()
    return _row_to_record(row) if row else None


def delete_analysis(session_id, analysis_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM analyses WHERE id = ? AND session_id = ?",
            (analysis_id, session_id),
        )
        conn.commit()


def clear_analyses(session_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM analyses WHERE session_id = ?",
            (session_id,),
        )
        conn.commit()


def get_dashboard_stats(session_id):
    with get_connection() as conn:
        summary = conn.execute(
            """
            SELECT
                COUNT(*) AS total,
                AVG(output_value) AS avg_degradation,
                SUM(CASE WHEN category = 'Rendah' THEN 1 ELSE 0 END) AS low_count,
                SUM(CASE WHEN category = 'Sedang' THEN 1 ELSE 0 END) AS medium_count,
                SUM(CASE WHEN category = 'Tinggi' THEN 1 ELSE 0 END) AS high_count
            FROM analyses
            WHERE session_id = ?
            """,
            (session_id,),
        ).fetchone()
        latest = conn.execute(
            "SELECT * FROM analyses WHERE session_id = ? ORDER BY id DESC LIMIT 1",
            (session_id,),
        ).fetchone()

    return {
        "total": summary["total"] or 0,
        "avg_degradation": round(float(summary["avg_degradation"]), 2)
        if summary["avg_degradation"] is not None
        else 0.0,
        "low_count": summary["low_count"] or 0,
        "medium_count": summary["medium_count"] or 0,
        "high_count": summary["high_count"] or 0,
        "latest": _row_to_record(latest) if latest else None,
    }
