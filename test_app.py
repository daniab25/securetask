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