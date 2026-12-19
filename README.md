# Flashcard Container App

A tiny flashcard web app (Flask + SQLite) packaged for Docker Compose.
Add cards, group them into decks, flip through them, shuffle, delete.

## Run it (home lab or anywhere with Docker)

```bash
git clone https://github.com/mastersaints888/flashcard-container-app
cd FlashCard-Container-App
docker compose up -d --build
```

Open `http://<server-ip>:5555`.

## Update after a `git pull`

```bash
git pull
docker compose up -d --build
```

Your cards are kept - they live in the `flashcard-data` Docker volume, not in the image.

## Load the starter cards

`seed/cards.json` has 30 cards: 10 for "Module 0", 10 for "GPU bandwidth" and 10 for "VRAM".
After the container is running, load them once:

```bash
docker compose exec flashcards python seed.py
```

Safe to re-run: cards that already exist (same deck + front) are skipped.
Add your own by editing `seed/cards.json`, then `docker compose up -d --build` and run the command again.

## Handy commands

| Task | Command |
|---|---|
| Logs | `docker compose logs -f` |
| Stop | `docker compose down` (keeps cards) |
| Stop and **delete cards** | `docker compose down -v` |
| Change port | edit the left number in `ports:` in `docker-compose.yml` |

## Back up the cards

```bash
docker compose cp flashcards:/data/flashcards.db ./flashcards-backup.db
```

## Run without Docker (dev)

```bash
pip install -r requirements.txt
python app.py        # http://localhost:5555, DB in ./data/
```

## Files

- `app.py` - the server and the JSON API
- `seed.py` + `seed/cards.json` - starter cards and the loader
- `templates/index.html` - the whole UI (one page, no build step)
- `Dockerfile` / `docker-compose.yml` - container setup

There is no login. Keep it on your LAN, or put it behind a reverse proxy with auth before exposing it.
