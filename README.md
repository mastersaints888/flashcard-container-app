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
- `templates/index.html` - the whole UI (one page, no build step)
- `Dockerfile` / `docker-compose.yml` - container setup

There is no login. Keep it on your LAN, or put it behind a reverse proxy with auth before exposing it.
