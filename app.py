from helpers import get_db
import sqlite3
from flask import Flask, render_template, request
from werkzeug.security import generate_password_hash
app = Flask(__name__)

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