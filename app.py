"""
Flashcard app - one small Flask server + one SQLite file.

PowerShell analogy: think of this file as a tiny script that listens on a port
and, for each URL (route), runs one function - like a hand-rolled
Start-Process HTTP listener, but Flask does the plumbing.

Routes:
  GET    /              -> the web page (templates/index.html)
  GET    /api/cards     -> list cards (optional ?deck=name)
  POST   /api/cards     -> add a card   {deck, front, back}
  DELETE /api/cards/<id>-> delete a card
  GET    /health        -> "ok" (used by the Docker healthcheck)
"""
import os
import sqlite3

from flask import Flask, g, jsonify, render_template, request

app = Flask(__name__)

# Where the database file lives. In Docker this is /data (a mounted volume),
# so the cards survive container rebuilds. Like an env var in PowerShell: $env:DB_PATH
DB_PATH = os.environ.get("DB_PATH", "data/flashcards.db")


def get_db():
    """Open one DB connection per request and reuse it until the request ends."""
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row  # rows behave like dicts (row["front"])
    return g.db


@app.teardown_appcontext
def close_db(exc):
    """Runs after every request - close the connection."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create the table the first time the app starts."""
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS cards (
               id    INTEGER PRIMARY KEY AUTOINCREMENT,
               deck  TEXT NOT NULL DEFAULT 'General',
               front TEXT NOT NULL,
               back  TEXT NOT NULL
           )"""
    )
    conn.commit()
    conn.close()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    return "ok"


@app.route("/api/cards", methods=["GET"])
def list_cards():
    deck = request.args.get("deck")
    db = get_db()
    if deck:
        rows = db.execute("SELECT * FROM cards WHERE deck = ? ORDER BY id", (deck,)).fetchall()
    else:
        rows = db.execute("SELECT * FROM cards ORDER BY deck, id").fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/api/cards", methods=["POST"])
def add_card():
    data = request.get_json(silent=True) or {}
    front = (data.get("front") or "").strip()
    back = (data.get("back") or "").strip()
    deck = (data.get("deck") or "General").strip() or "General"
    if not front or not back:
        return jsonify({"error": "front and back are required"}), 400
    db = get_db()
    cur = db.execute(
        "INSERT INTO cards (deck, front, back) VALUES (?, ?, ?)", (deck, front, back)
    )
    db.commit()
    return jsonify({"id": cur.lastrowid, "deck": deck, "front": front, "back": back}), 201


@app.route("/api/cards/<int:card_id>", methods=["DELETE"])
def delete_card(card_id):
    db = get_db()
    db.execute("DELETE FROM cards WHERE id = ?", (card_id,))
    db.commit()
    return "", 204


# Create the table on import, so it works under gunicorn as well as `python app.py`.
init_db()

if __name__ == "__main__":
    # Dev only: `python app.py`. In Docker, gunicorn runs the app instead.
    app.run(host="0.0.0.0", port=5555, debug=True)
