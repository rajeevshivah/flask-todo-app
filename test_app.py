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
    assert b"No tasks yet" in res.data


def test_toggle_and_delete(client):
    client.post("/add", data={"title": "Push to GitHub"})
    client.post("/toggle/1")
    assert b'class="done"' in client.get("/").data
    client.post("/delete/1")
    assert b"Push to GitHub" not in client.get("/").data


def test_health(client):
    res = client.get("/health")
    assert res.get_json()["status"] == "ok"
