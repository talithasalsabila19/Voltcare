import os
import secrets
import uuid

from flask import Flask, abort, redirect, render_template, request, session, url_for

from db import (
    clear_analyses,
    delete_analysis,
    get_analysis,
    get_dashboard_stats,
    init_db,
    list_analyses,
    save_analysis,
)
from fuzzy_logic import (
    MEMBERSHIP_SPECS,
    RULE_SPECS,
    analyze_battery,
    validate_input,
)


def _load_or_create_secret_key():
    env_key = os.environ.get("VOLTCARE_SECRET_KEY")
    if env_key:
        return env_key
    key_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".secret_key")
    if os.path.exists(key_file):
        with open(key_file, "r", encoding="utf-8") as f:
            stored = f.read().strip()
            if stored:
                return stored
    new_key = secrets.token_hex(32)
    with open(key_file, "w", encoding="utf-8") as f:
        f.write(new_key)
    return new_key


app = Flask(__name__)
app.secret_key = _load_or_create_secret_key()
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
init_db()


def get_session_id():
    sid = session.get("voltcare_sid")
    if not sid:
        sid = uuid.uuid4().hex
        session["voltcare_sid"] = sid
        session.permanent = True
    return sid


@app.get("/")
def landing():
    sid = get_session_id()
    stats = get_dashboard_stats(sid)
    return render_template(
        "landing.html",
        rule_count=len(RULE_SPECS),
        stats=stats,
    )


@app.get("/dashboard")
def dashboard():
    sid = get_session_id()
    stats = get_dashboard_stats(sid)
    recent_analyses = list_analyses(sid, limit=6)
    return render_template(
        "dashboard.html",
        active_page="dashboard",
        stats=stats,
        recent_analyses=recent_analyses,
        rule_count=len(RULE_SPECS),
    )


@app.get("/analisis")
def analyze_form():
    get_session_id()
    preset = request.args.get("preset", "")
    presets = {
        "baik": {
            "device_label": "Simulasi Kondisi Baik",
            "temperature": "25",
            "battery_age": "0.5",
            "usage_intensity": "20",
            "charging_cycles": "100",
        },
        "sedang": {
            "device_label": "Simulasi Kondisi Sedang",
            "temperature": "33",
            "battery_age": "2",
            "usage_intensity": "55",
            "charging_cycles": "600",
        },
        "buruk": {
            "device_label": "Simulasi Kondisi Buruk",
            "temperature": "45",
            "battery_age": "4",
            "usage_intensity": "90",
            "charging_cycles": "1300",
        },
    }
    form_data = presets.get(preset)
    return render_template(
        "analyze.html",
        active_page="analisis",
        form_data=form_data,
        active_preset=preset,
    )


@app.post("/analyze")
def analyze():
    sid = get_session_id()
    field_names = {
        "temperature": "Suhu baterai",
        "battery_age": "Usia baterai",
        "usage_intensity": "Intensitas penggunaan",
        "charging_cycles": "Jumlah siklus pengisian",
    }

    try:
        values = {
            name: float(request.form.get(name, ""))
            for name in field_names
        }
    except (TypeError, ValueError):
        return (
            render_template(
                "analyze.html",
                active_page="analisis",
                error="Semua parameter numerik wajib diisi dengan angka yang valid.",
                form_data=request.form,
            ),
            400,
        )

    validation_error = validate_input(
        values["temperature"],
        values["battery_age"],
        values["usage_intensity"],
        values["charging_cycles"],
    )
    if validation_error:
        return (
            render_template(
                "analyze.html",
                active_page="analisis",
                error=validation_error,
                form_data=request.form,
            ),
            400,
        )

    result = analyze_battery(
        values["temperature"],
        values["battery_age"],
        values["usage_intensity"],
        values["charging_cycles"],
    )
    device_label = request.form.get("device_label", "").strip()
    analysis_id = save_analysis(sid, device_label, result)
    return redirect(url_for("result_detail", analysis_id=analysis_id))


@app.get("/hasil/<int:analysis_id>")
def result_detail(analysis_id):
    sid = get_session_id()
    record = get_analysis(sid, analysis_id)
    if not record:
        abort(404)
    return render_template(
        "result.html",
        active_page="analisis",
        record=record,
        result=record["result"],
    )


@app.get("/riwayat")
def history():
    sid = get_session_id()
    selected_category = request.args.get("kategori", "")
    analyses = list_analyses(sid, limit=100, category=selected_category)
    stats = get_dashboard_stats(sid)
    return render_template(
        "history.html",
        active_page="riwayat",
        analyses=analyses,
        selected_category=selected_category,
        stats=stats,
    )


@app.post("/riwayat/<int:analysis_id>/hapus")
def remove_history_item(analysis_id):
    sid = get_session_id()
    delete_analysis(sid, analysis_id)
    return redirect(url_for("history"))


@app.post("/riwayat/hapus-semua")
def remove_all_history():
    sid = get_session_id()
    clear_analyses(sid)
    return redirect(url_for("history"))


@app.get("/metode")
def fuzzy_method():
    return render_template(
        "method.html",
        active_page="metode",
        membership_specs=MEMBERSHIP_SPECS,
        rule_specs=RULE_SPECS,
    )


@app.get("/panduan")
def guide():
    return render_template(
        "guide.html",
        active_page="panduan",
    )


if __name__ == "__main__":
    app.run(debug=True)
