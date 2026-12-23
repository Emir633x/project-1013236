from flask import Flask, render_template, request, redirect, session, flash, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from helpers import get_db
import sqlite3
import secrets

app = Flask(__name__)
app.config["SECRET_KEY"] = secrets.token_hex(32)
@app.route("/")
def index():
    return render_template("index.html")
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirmation = request.form.get("confirmation", "")
        if not username:
            return "Username is required", 400

        if not password:
            return "Password is required", 400

        if password != confirmation:
            return "Passwords do not match", 400
       
        password_hash = generate_password_hash(password)

        db = get_db()

        try:
            db.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (username, password_hash)
            )
            db.commit()

        except sqlite3.IntegrityError:
            return "Username already exists", 400

        finally:
            db.close()

        return "Registration successful!"
       


        

    return render_template("register.html")
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        db = get_db()

        user = db.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        db.close()

        if user is None or not check_password_hash(user["password_hash"], password):
            return "Invalid username or password", 400

        session.clear()
        session["user_id"] = user["id"]
        session["username"] = user["username"]

        return redirect("/")

    return render_template("login.html")
@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect("/")