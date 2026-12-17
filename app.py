import os
import logging
import sqlite3
import re

from flask import Flask, render_template, request, session, redirect, abort
from dotenv import load_dotenv
from werkzeug.security import check_password_hash
from cryptography.fernet import Fernet
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_wtf.csrf import CSRFProtect

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY")
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.logger.setLevel(logging.INFO)

box = Fernet(os.environ.get("DATA_KEY"))

# Defence switches for the demo: all ON unless .env says false
RBAC_ON = os.environ.get("RBAC_ON", "true") == "true"
app.config["RATELIMIT_ENABLED"] = os.environ.get("RATE_LIMIT_ON", "true") == "true"
app.config["WTF_CSRF_ENABLED"] = os.environ.get("CSRF_ON", "true") == "true"

limiter = Limiter(get_remote_address, app=app, storage_uri="memory://")
csrf = CSRFProtect(app)


@app.errorhandler(400)
def bad_request(e):
    return render_template("error.html", code=400, message="Bad request."), 400


@app.errorhandler(403)
def forbidden(e):
    return render_template("error.html", code=403, message="You are not allowed to do that."), 403


@app.errorhandler(404)
def not_found(e):
    return render_template("error.html", code=404, message="Page not found."), 404


@app.errorhandler(429)
def too_many(e):
    return render_template("error.html", code=429, message="Too many attempts. Wait a minute."), 429


@app.errorhandler(500)
def server_error(e):
    return render_template("error.html", code=500, message="Something went wrong."), 500


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def login():
    message = None

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if not re.fullmatch(r"[a-z]{3,20}", username):
            return "Username: 3 to 20 lowercase letters only.", 400

        db = sqlite3.connect("securetask.db")
        sql = "SELECT id, password_hash, role FROM users WHERE username = ?"
        row = db.execute(sql, [username]).fetchone()
        db.close()

        if row and check_password_hash(row[1], password):
            session.clear()
            session["user_id"] = row[0]
            session["role"] = row[2]
            app.logger.info("Login successful")
            return redirect("/tasks")

        app.logger.warning("Login failed")
        message = "Wrong username or password."

    return render_template("login.html", message=message)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/tasks")
def tasks():
    if "user_id" not in session:
        return redirect("/login")

    db = sqlite3.connect("securetask.db")
    sql = "SELECT id, description, done FROM tasks WHERE user_id = ?"
    rows = db.execute(sql, [session["user_id"]]).fetchall()
    db.close()

    my_tasks = []
    for task_id, token, done in rows:
        description = box.decrypt(token.encode()).decode()
        my_tasks.append((task_id, description, done))

    return render_template("tasks.html", tasks=my_tasks)


@app.route("/add", methods=["GET", "POST"])
def add():
    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":
        description = request.form.get("description", "")

        if not re.fullmatch(r"[A-Za-z0-9 .,!?'-]{1,100}", description):
            return "Task: 1 to 100 letters, numbers, spaces or . , ! ? ' - only.", 400

        token = box.encrypt(description.encode()).decode()

        db = sqlite3.connect("securetask.db")
        sql = "INSERT INTO tasks (user_id, description) VALUES (?, ?)"
        db.execute(sql, [session["user_id"], token])
        db.commit()
        db.close()

        app.logger.info("Task added")
        return redirect("/tasks")

    return render_template("add.html")


@app.route("/complete/<int:task_id>", methods=["POST"])
def complete(task_id):
    if "user_id" not in session:
        return redirect("/login")

    db = sqlite3.connect("securetask.db")
    sql = "UPDATE tasks SET done = 1 WHERE id = ? AND user_id = ?"
    changed = db.execute(sql, [task_id, session["user_id"]]).rowcount
    db.commit()
    db.close()

    if changed == 0:
        app.logger.warning("DENIED: user %s tried to complete task %s", session["user_id"], task_id)
        abort(403)

    return redirect("/tasks")


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete(task_id):
    if "user_id" not in session:
        return redirect("/login")

    db = sqlite3.connect("securetask.db")
    sql = "DELETE FROM tasks WHERE id = ? AND user_id = ?"
    changed = db.execute(sql, [task_id, session["user_id"]]).rowcount
    db.commit()
    db.close()

    if changed == 0:
        app.logger.warning("DENIED: user %s tried to delete task %s", session["user_id"], task_id)
        abort(403)

    return redirect("/tasks")


@app.route("/admin")
def admin():
    if "user_id" not in session:
        return redirect("/login")

    if RBAC_ON and session.get("role") != "admin":
        app.logger.warning("DENIED: user %s tried to open the admin page", session["user_id"])
        abort(403)

    db = sqlite3.connect("securetask.db")
    users = db.execute("SELECT username, role FROM users").fetchall()
    db.close()

    return render_template("admin.html", users=users)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)