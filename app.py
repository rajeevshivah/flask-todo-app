"""
Class Task Board - a tiny Flask app used to teach Git branching.

main branch    -> v1.0 : add, complete and delete tasks
feature branch -> v1.1 : NEW - every task gets a priority (high / medium / low)
                         + filter buttons + tasks sorted by priority
"""
import os
import sqlite3

from flask import Flask, g, jsonify, redirect, render_template, request, url_for

APP_VERSION = "v1.1"  # NEW: bumped version so students can see the change go live

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DB_PATH", os.path.join(BASE_DIR, "tasks.db"))

PRIORITIES = ["high", "medium", "low"]  # NEW

app = Flask(__name__)


# ---------------- Database helpers ----------------
def get_db():
    """Open one database connection per request."""
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create the tasks table if it does not exist yet."""
    con = sqlite3.connect(DB_PATH)
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            title      TEXT    NOT NULL,
            done       INTEGER NOT NULL DEFAULT 0,
            created_at TEXT    DEFAULT CURRENT_TIMESTAMP,
            priority   TEXT    NOT NULL DEFAULT 'medium'
        )
        """
    )
    # NEW: an old database (from v1.0) has no priority column - add it.
    columns = [row[1] for row in con.execute("PRAGMA table_info(tasks)")]
    if "priority" not in columns:
        con.execute(
            "ALTER TABLE tasks ADD COLUMN priority TEXT NOT NULL DEFAULT 'medium'"
        )
    con.commit()
    con.close()


init_db()


# ---------------- Routes ----------------
@app.route("/")
def index():
    # NEW: optional filter, e.g. /?priority=high
    selected = request.args.get("priority", "all")
    order = """
        ORDER BY done ASC,
                 CASE priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END,
                 id DESC
    """
    db = get_db()
    if selected in PRIORITIES:
        tasks = db.execute(
            "SELECT * FROM tasks WHERE priority = ? " + order, (selected,)
        ).fetchall()
    else:
        selected = "all"
        tasks = db.execute("SELECT * FROM tasks " + order).fetchall()

    pending = sum(1 for t in tasks if not t["done"])
    return render_template(
        "index.html",
        tasks=tasks,
        pending=pending,
        version=APP_VERSION,
        priorities=PRIORITIES,
        selected=selected,
    )


@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()
    priority = request.form.get("priority", "medium")  # NEW
    if priority not in PRIORITIES:
        priority = "medium"
    if title:
        db = get_db()
        db.execute(
            "INSERT INTO tasks (title, priority) VALUES (?, ?)",
            (title[:200], priority),
        )
        db.commit()
    return redirect(url_for("index"))


@app.route("/toggle/<int:task_id>", methods=["POST"])
def toggle_task(task_id):
    db = get_db()
    db.execute("UPDATE tasks SET done = 1 - done WHERE id = ?", (task_id,))
    db.commit()
    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()
    return redirect(url_for("index"))


@app.route("/health")
def health():
    """Quick check that the server is alive - also shows which version is live."""
    return jsonify(status="ok", version=APP_VERSION)


if __name__ == "__main__":
    app.run(debug=True)
