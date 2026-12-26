import sqlite3
from pathlib import Path

def get_db():
    db = sqlite3.connect("hangman.db")
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db
def get_random_word(difficulty):
    db = get_db()

    word = db.execute(
        "SELECT * FROM words WHERE difficulty = ? ORDER BY RANDOM() LIMIT 1",
        (difficulty,)
    ).fetchone()

    db.close()

    return word
def hide_word(word, guessed_letters):
    hidden = []

    for letter in word:
        if letter in guessed_letters:
            hidden.append(letter)
        else:
            hidden.append("_")

    return " ".join(hidden)
def save_game(user_id, word_id, result):
    db = get_db()

    db.execute(
        "INSERT INTO games (user_id, word_id, result) VALUES (?, ?, ?)",
        (user_id, word_id, result)
    )

    db.commit()
    db.close()


def bubble_sort(players):
    n = len(players)

    for i in range(n - 1):
        for j in range(n - i - 1):

            if players[j]["wins"] < players[j + 1]["wins"]:
                players[j], players[j + 1] = players[j + 1], players[j]

            
    return players
def init_db():
    folder = Path(__file__).resolve().parent
    database = folder / "hangman.db"

    if not database.exists():
        db = sqlite3.connect(database)

        try:
            schema = (folder / "schema.sql").read_text(encoding="utf-8")
            seed = (folder / "seed.sql").read_text(encoding="utf-8")

            db.executescript(schema)
            db.executescript(seed)
            db.commit()
        finally:
            db.close()