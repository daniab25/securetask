import sqlite3

from app import app

client = app.test_client()


def login(username, password):
    c = app.test_client()
    c.post("/login", data={"username": username, "password": password})
    return c


def last_task_id():
    db = sqlite3.connect("securetask.db")
    row = db.execute("SELECT id FROM tasks ORDER BY id DESC LIMIT 1").fetchone()
    db.close()
    return row[0]


def test_home_page_works():
    r = client.get("/")
    assert r.status_code == 200
    assert b"SecureTask" in r.data


def test_unknown_page_shows_error_page():
    r = client.get("/abc")
    assert r.status_code == 404
    assert b"Page not found" in r.data


def test_login_with_right_password():
    r = client.post("/login", data={"username": "sara", "password": "sara-green-tiger-2026"})
    assert r.status_code == 302


def test_login_with_wrong_password():
    r = client.post("/login", data={"username": "sara", "password": "wrong"})
    assert b"Wrong username or password" in r.data


def test_tasks_page_needs_login():
    c = app.test_client()
    r = c.get("/tasks")
    assert r.status_code == 302


def test_user_sees_only_own_tasks():
    sara = login("sara", "sara-green-tiger-2026")
    sara.post("/add", data={"description": "Sara secret task"})
    assert b"Sara secret task" in sara.get("/tasks").data

    ali = login("ali", "ali-blue-river-2026")
    assert b"Sara secret task" not in ali.get("/tasks").data


def test_owner_can_complete_own_task():
    sara = login("sara", "sara-green-tiger-2026")
    sara.post("/add", data={"description": "Sara task to finish"})
    r = sara.post("/complete/" + str(last_task_id()))
    assert r.status_code == 302


def test_other_user_cannot_delete_my_task():
    sara = login("sara", "sara-green-tiger-2026")
    sara.post("/add", data={"description": "Sara task to keep"})

    ali = login("ali", "ali-blue-river-2026")
    r = ali.post("/delete/" + str(last_task_id()))
    assert r.status_code == 403


def test_bad_username_is_rejected():
    r = client.post("/login", data={"username": "sara' --", "password": "x"})
    assert r.status_code == 400


def test_bad_task_is_rejected():
    sara = login("sara", "sara-green-tiger-2026")
    r = sara.post("/add", data={"description": "<script>alert(1)</script>"})
    assert r.status_code == 400


def test_too_long_task_is_rejected():
    sara = login("sara", "sara-green-tiger-2026")
    r = sara.post("/add", data={"description": "a" * 101})
    assert r.status_code == 400


def test_task_is_encrypted_in_database():
    sara = login("sara", "sara-green-tiger-2026")
    sara.post("/add", data={"description": "Sara private plan"})

    db = sqlite3.connect("securetask.db")
    row = db.execute("SELECT description FROM tasks ORDER BY id DESC LIMIT 1").fetchone()
    db.close()

    assert "Sara private plan" not in row[0]


def test_normal_user_cannot_open_admin_page():
    sara = login("sara", "sara-green-tiger-2026")
    r = sara.get("/admin")
    assert r.status_code == 403


def test_admin_can_open_admin_page():
    admin = login("admin", "admin-red-mountain-2026")
    r = admin.get("/admin")
    assert r.status_code == 200