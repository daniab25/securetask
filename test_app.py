from app import app

client = app.test_client()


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
    sara = app.test_client()
    sara.post("/login", data={"username": "sara", "password": "sara-green-tiger-2026"})
    sara.post("/add", data={"description": "Sara secret task"})
    assert b"Sara secret task" in sara.get("/tasks").data

    ali = app.test_client()
    ali.post("/login", data={"username": "ali", "password": "ali-blue-river-2026"})
    assert b"Sara secret task" not in ali.get("/tasks").data