"""
Load starter cards from seed/cards.json into the database.

Safe to run more than once: a card is skipped if the same deck + front
already exists, so you never get duplicates. (PowerShell analogy: like
Import-Csv piped into a loop that does `if (-not $exists) { add }`.)

Run it inside the container:
    docker compose exec flashcards python seed.py
Or locally:
    python seed.py
"""
import json
import os
import sqlite3

# Importing app also creates the table if it doesn't exist yet.
from app import DB_PATH

# seed/cards.json sits next to this file.
SEED_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seed", "cards.json")

with open(SEED_FILE, encoding="utf-8") as f:
    cards = json.load(f)

db = sqlite3.connect(DB_PATH)
added = 0
skipped = 0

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
db.close()
print(f"Added {added} cards, skipped {skipped} already present.")
