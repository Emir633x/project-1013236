from flask import Flask, render_template, request, redirect, session, flash, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from helpers import get_db, get_random_word
import sqlite3
import secrets
from helpers import get_db, get_random_word, hide_word, save_game, bubble_sort 
from helpers import init_db

app = Flask(__name__)
init_db()
app.config["SECRET_KEY"] = secrets.token_hex(32)


def hide_word(word, guessed_letters):
    guessed_letters = set(guessed_letters)
    display_word = "".join(
        letter if letter.upper() in guessed_letters else "_"
        for letter in word
    )
    return render_template(
        "game.html",
        word=display_word,
        guessed_letters=sorted(guessed_letters),
        attempts=session.get("attempts", 6)
    )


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
@app.route("/difficulty")
def difficulty():
    if "user_id" not in session:
        return redirect("/login")

    return render_template("difficulty.html")
@app.route("/game", methods=["POST"])
def game():
    if "user_id" not in session:
        return redirect("/login")

    difficulty = request.form.get("difficulty")

    if difficulty not in ["easy", "medium", "hard"]:
        return "Invalid difficulty", 400

    word = get_random_word(difficulty)

    if word is None:
        return "No words available", 400

    session["word_id"] = word["id"]
    session["guessed_letters"] = []
    session["attempts"] = 6

    return hide_word(word["word"], [])
@app.route("/guess", methods=["POST"])
def guess():
    if "user_id" not in session:
        return redirect("/login")

    if "word_id" not in session:
        return redirect("/difficulty")

    letter = request.form.get("letter", "").strip().upper()

    if len(letter) != 1 or not letter.isascii() or not letter.isalpha():
        return "Please enter a single letter (A-Z)", 400

    db = get_db()

    word = db.execute(
        "SELECT * FROM words WHERE id = ?",
        (session["word_id"],)
    ).fetchone()
    db.close()

    if word is None:
        return redirect("/difficulty")

    guessed_letters = set(session.get("guessed_letters", []))

    if letter not in guessed_letters:
        guessed_letters.add(letter)
        session["guessed_letters"] = sorted(guessed_letters)

        if letter not in word["word"].upper():
            session["attempts"] = max(0, session.get("attempts", 6) - 1)
    if all(letter in guessed_letters for letter in word["word"].upper()):
        save_game(session["user_id"], session["word_id"], "win")
        session.pop("word_id", None)
        return render_template(
            "game.html",
            word=word["word"].upper(),
            attempts=session["attempts"],
            guessed_letters=guessed_letters,
            message="Congratulations! You won!"
        )

    if session["attempts"] <= 0:
        save_game(session["user_id"], session["word_id"], "loss")
        session.pop("word_id", None)
        return render_template(
            "game.html",
            word=word["word"].upper(),
            attempts=0,
            guessed_letters=guessed_letters,
            message="Game Over! You lost!"
        )

    return hide_word(word["word"], guessed_letters)
@app.route("/statistics")
def statistics():
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()

    stats = db.execute("""
        SELECT COUNT(*) AS total,
               COUNT(CASE WHEN result = 'win' THEN 1 END) AS wins,
               COUNT(CASE WHEN result = 'loss' THEN 1 END) AS losses
        FROM games
        WHERE user_id = ?
    """, (session["user_id"],)).fetchone()

    db.close()

    total = stats["total"]
    wins = stats["wins"]
    losses = stats["losses"]

    if total > 0:
        win_rate = round((wins / total) * 100, 2)
    else:
        win_rate = 0

    return render_template("statistics.html",
                           total=total,
                           wins=wins,
                           losses=losses,
                           win_rate=win_rate)
@app.route("/words")
def words():
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()

    words = db.execute(
        "SELECT * FROM words ORDER BY id"
    ).fetchall()

    db.close()

    return render_template("words.html", words=words)

@app.route("/add_word", methods=["POST"])
def add_word():
    if "user_id" not in session:
        return redirect("/login")

    word = request.form.get("word", "").strip().lower()
    difficulty = request.form.get("difficulty")

    if not word.isascii() or not word.isalpha():
        return "Invalid word", 400

    if difficulty not in ["easy", "medium", "hard"]:
        return "Invalid difficulty", 400

    db = get_db()

    try:
        db.execute(
            "INSERT INTO words (word, difficulty) VALUES (?, ?)",
            (word, difficulty)
        )
        db.commit()

    except sqlite3.IntegrityError:
        return "Word already exists", 400

    finally:
        db.close()

    return redirect("/words")
@app.route("/edit_word/<int:word_id>", methods=["POST"])
def edit_word(word_id):
    if "user_id" not in session:
        return redirect("/login")

    word = request.form.get("word", "").strip().lower()
    difficulty = request.form.get("difficulty")

    if not word.isascii() or not word.isalpha():
        return "Invalid word", 400

    if difficulty not in ["easy", "medium", "hard"]:
        return "Invalid difficulty", 400

    db = get_db()

    try:
        db.execute(
            "UPDATE words SET word = ?, difficulty = ? WHERE id = ?",
            (word, difficulty, word_id)
        )
        db.commit()

    except sqlite3.IntegrityError:
        return "Word already exists", 400

    finally:
        db.close()

    return redirect("/words")
@app.route("/delete_word/<int:word_id>", methods=["POST"])
def delete_word(word_id):
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()

    try:
        db.execute(
            "DELETE FROM words WHERE id = ?",
            (word_id,)
        )
        db.commit()

    except sqlite3.IntegrityError:
        return "This word is used in game history.", 400

    finally:
        db.close()

    return redirect("/words")
@app.route("/leaderboard")
def leaderboard():
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()

    players = db.execute("""
        SELECT users.username,
               COUNT(games.id) AS wins
        FROM users
        LEFT JOIN games ON users.id = games.user_id
        AND games.result = 'win'
        GROUP BY users.id, users.username
    """).fetchall()

    db.close()

    players = bubble_sort(players)

    return render_template("leaderboard.html", players=players)