import sqlite3
from werkzeug.security import generate_password_hash

db = sqlite3.connect("securetask.db")
db.execute("DROP TABLE IF EXISTS users")
db.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password_hash TEXT, role TEXT)")

users = [
    ("sara", generate_password_hash("sara-green-tiger-2026"), "user"),
    ("ali", generate_password_hash("ali-blue-river-2026"), "user"),
    ("admin", generate_password_hash("admin-red-mountain-2026"), "admin"),
]
db.executemany("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)", users)

db.execute("DROP TABLE IF EXISTS tasks")
db.execute("CREATE TABLE tasks (id INTEGER PRIMARY KEY, user_id INTEGER, description TEXT, done INTEGER DEFAULT 0)")

db.commit()
print("securetask.db is ready.")