"""
Load starter cards from seed/cards.json into the database.

Safe to run more than once: a card is skipped if the same deck + front
already exists, so you never get duplicates. (PowerShell analogy: like
Import-Csv piped into a loop that does `if (-not $exists) { add }`.)

Three ways to use it:
    docker compose exec flashcards python seed.py     (command line, in the container)
    python seed.py                                     (command line, locally)
    the "Reload seed file" / "Update from GitHub" buttons in the web page
        (app.py imports this file and calls seed_cards()).

Note: this only ever ADDS cards. It never edits or deletes existing ones.
"""
import json
import os
import sqlite3

# seed/cards.json sits next to this file.
SEED_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seed", "cards.json")


def load_seed_file():
    """Read seed/cards.json from disk and return the list of cards."""
    with open(SEED_FILE, encoding="utf-8") as f:
        return json.load(f)


def check_cards(cards):
    """Make sure the data looks like [{deck, front, back}, ...] before we touch the DB.

    Raises ValueError with a readable message if it doesn't.
    """
    if not isinstance(cards, list):
        raise ValueError("cards data must be a list")
    for i, c in enumerate(cards):
        if not isinstance(c, dict):
            raise ValueError(f"card #{i + 1} is not an object")
        for key in ("deck", "front", "back"):
            if not isinstance(c.get(key), str) or not c[key].strip():
                raise ValueError(f"card #{i + 1} is missing '{key}'")


def seed_cards(cards, db_path):
    """Add every card that isn't already there. Returns (added, skipped)."""
    check_cards(cards)

    db = sqlite3.connect(db_path)
    added = 0
    skipped = 0
    try:
        for c in cards:
            # Does this exact card already exist?
            row = db.execute(
                "SELECT 1 FROM cards WHERE deck = ? AND front = ?", (c["deck"], c["front"])
            ).fetchone()
            if row:
                skipped += 1
                continue
            db.execute(
                "INSERT INTO cards (deck, front, back) VALUES (?, ?, ?)",
                (c["deck"], c["front"], c["back"]),
            )
            added += 1
        db.commit()
    finally:
        db.close()
    return added, skipped


if __name__ == "__main__":
    # Importing app also creates the table if it doesn't exist yet.
    from app import DB_PATH

    added, skipped = seed_cards(load_seed_file(), DB_PATH)
    print(f"Added {added} cards, skipped {skipped} already present.")
