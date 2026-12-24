import sqlite3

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