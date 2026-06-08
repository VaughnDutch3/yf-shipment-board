from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import hashlib
import os

app = Flask(__name__)

# ---------------- DATABASE SETUP ----------------
def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fullname TEXT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------------- HOME (LOGIN PAGE) ----------------
@app.route("/")
def home():
    return render_template("login.html")

# ---------------- CREATE ACCOUNT PAGE ----------------
@app.route("/create", methods=["GET"])
def create_page():
    return render_template("create_account.html")

# ---------------- REGISTER USER ----------------
@app.route("/create", methods=["POST"])
def create_account():
    fullname = request.form["fullname"]
    username = request.form["username"]
    password = request.form["password"]

    hashed_password = hashlib.sha256(password.encode()).hexdigest()

    try:
        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute(
            "INSERT INTO users (fullname, username, password) VALUES (?, ?, ?)",
            (fullname, username, hashed_password)
        )
        conn.commit()
        conn.close()

        return redirect(url_for("home"))

    except sqlite3.IntegrityError:
        return "Username already exists!"

# ---------------- LOGIN CHECK ----------------
@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = hashlib.sha256(request.form["password"].encode()).hexdigest()

    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    )
    user = c.fetchone()
    conn.close()

    if user:
        return f"Welcome {user[1]}!"
    else:
        return "Invalid username or password"

# ---------------- RUN APP (LOCAL + CLOUD SAFE) ----------------
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)