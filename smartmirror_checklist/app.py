from flask import Flask, render_template, request, jsonify, redirect, url_for
import sqlite3
import uuid
from datetime import datetime
import os

app = Flask(__name__, template_folder="templates", static_folder="static")

DB_PATH = "checklist.db"
SESSIONS = {}


# =====================
# DB
# =====================
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as db:
        db.execute("""
        CREATE TABLE IF NOT EXISTS items (
            name TEXT PRIMARY KEY,
            miss INTEGER DEFAULT 0,
            created_at TEXT
        )
        """)


def get_items():
    with get_db() as db:
        rows = db.execute(
            "SELECT * FROM items ORDER BY miss DESC, created_at ASC"
        ).fetchall()
        return [dict(r) for r in rows]


def add_item(name):
    with get_db() as db:
        db.execute(
            "INSERT OR IGNORE INTO items VALUES (?, 0, ?)",
            (name, datetime.now().isoformat())
        )


def inc_miss(name):
    with get_db() as db:
        db.execute(
            "UPDATE items SET miss = miss + 1 WHERE name = ?",
            (name,)
        )


# =====================
# Pages
# =====================
@app.route("/")
def root():
    return redirect("/items")


@app.route("/items")
def items_page():
    return render_template("items.html", items=get_items())


@app.route("/checklist")
def checklist_page():
    items = get_items()
    return render_template("checklist.html", has_items=len(items) > 0)


# =====================
# API
# =====================
@app.route("/api/items/add", methods=["POST"])
def api_add_item():
    name = request.json.get("name", "").strip()
    if name:
        add_item(name)
    return jsonify({"ok": True})


@app.route("/api/checklist/start")
def api_start():
    items = get_items()
    sid = str(uuid.uuid4())

    SESSIONS[sid] = {
        "items": items,
        "idx": 0
    }

    if not items:
        return jsonify({"session_id": sid, "item": None})

    first = items[0]
    return jsonify({
        "session_id": sid,
        "item": {
            "name": first["name"],
            "reason": f"지금까지 {first['miss']}번 까먹었어요"
        }
    })


@app.route("/api/checklist/submit", methods=["POST"])
def api_submit():
    data = request.json
    sid = data["session_id"]
    action = data["action"]
    name = data["item"]

    session = SESSIONS.get(sid)
    if not session:
        return jsonify({"next_item": None})

    if action == "forgot":
        inc_miss(name)

    session["idx"] += 1
    idx = session["idx"]

    if idx >= len(session["items"]):
        return jsonify({"next_item": None})

    nxt = session["items"][idx]
    return jsonify({
        "next_item": {
            "name": nxt["name"],
            "reason": f"지금까지 {nxt['miss']}번 까먹었어요"
        }
    })


# =====================
# Run
# =====================
if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8080)