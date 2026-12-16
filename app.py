import os
import logging
import sqlite3

from flask import Flask, render_template, request, session, redirect
from dotenv import load_dotenv
from werkzeug.security import check_password_hash

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY")
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.logger.setLevel(logging.INFO)


@app.errorhandler(404)
def not_found(e):
    return render_template("error.html", code=404, message="Page not found."), 404


@app.errorhandler(500)
def server_error(e):
    return render_template("error.html", code=500, message="Something went wrong."), 500


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    message = None

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        db = sqlite3.connect("securetask.db")
        sql = "SELECT id, password_hash, role FROM users WHERE username = ?"
        row = db.execute(sql, [username]).fetchone()
        db.close()

        if row and check_password_hash(row[1], password):
            session.clear()
            session["user_id"] = row[0]
            session["role"] = row[2]
            app.logger.info("Login successful")
            return redirect("/")

        app.logger.warning("Login failed")
        message = "Wrong username or password."

    return render_template("login.html", message=message)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run()