"""Run with:  pytest -v"""
import pytest

import app as app_module


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Use a fresh, temporary database for every test
    monkeypatch.setattr(app_module, "DB_PATH", str(tmp_path / "test.db"))
    app_module.init_db()
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as c:
        yield c


def test_home_page_loads(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Class Task Board" in res.data


def test_add_task(client):
    client.post("/add", data={"title": "Learn git branch"})
    res = client.get("/")
    assert b"Learn git branch" in res.data


def test_empty_task_is_ignored(client):
    client.post("/add", data={"title": "   "})
    res = client.get("/")
    assert b"No tasks here yet" in res.data


def test_toggle_and_delete(client):
    client.post("/add", data={"title": "Push to GitHub"})
    client.post("/toggle/1")
    assert b'class="done"' in client.get("/").data
    client.post("/delete/1")
    assert b"Push to GitHub" not in client.get("/").data


def test_health(client):
    res = client.get("/health")
    assert res.get_json()["status"] == "ok"


# ---------- NEW tests for feature/priority ----------
def test_add_task_with_priority(client):
    client.post("/add", data={"title": "Fix login bug", "priority": "high"})
    res = client.get("/")
    assert b"Fix login bug" in res.data
    assert b'class="tag high"' in res.data


def test_invalid_priority_falls_back_to_medium(client):
    client.post("/add", data={"title": "Random task", "priority": "urgent!!"})
    assert b'class="tag medium"' in client.get("/").data


def test_filter_by_priority(client):
    client.post("/add", data={"title": "Deploy app", "priority": "high"})
    client.post("/add", data={"title": "Water plants", "priority": "low"})
    res = client.get("/?priority=high")
    assert b"Deploy app" in res.data
    assert b"Water plants" not in res.data


def test_high_priority_shows_first(client):
    client.post("/add", data={"title": "Low thing", "priority": "low"})
    client.post("/add", data={"title": "High thing", "priority": "high"})
    html = client.get("/").data
    assert html.index(b"High thing") < html.index(b"Low thing")


def test_old_database_gets_priority_column(tmp_path, monkeypatch):
    """A v1.0 database (no priority column) must still work after upgrade."""
    import sqlite3
    old_db = tmp_path / "old.db"
    con = sqlite3.connect(old_db)
    con.execute("CREATE TABLE tasks (id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0, "
                "created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
    con.execute("INSERT INTO tasks (title) VALUES ('old task')")
    con.commit(); con.close()

    monkeypatch.setattr(app_module, "DB_PATH", str(old_db))
    app_module.init_db()
    with app_module.app.test_client() as c:
        html = c.get("/").data
    assert b"old task" in html and b'class="tag medium"' in html
