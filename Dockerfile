# Small official Python image.
FROM python:3.12-slim

WORKDIR /app

# Install dependencies first so Docker caches this layer
# (re-installs only when requirements.txt changes, not on every code edit).
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the app code.
COPY app.py seed.py ./
COPY templates ./templates
COPY seed ./seed

# Run as a non-root user, and give it the folder where the database lives.
RUN useradd --create-home appuser && mkdir /data && chown appuser /data
USER appuser

# Where app.py stores the SQLite file (mounted as a volume in docker-compose.yml).
ENV DB_PATH=/data/flashcards.db

EXPOSE 5555

# gunicorn = production web server for Flask.
# 1 worker + 4 threads keeps SQLite happy (one process writing to the file).
CMD ["gunicorn", "--bind", "0.0.0.0:5555", "--workers", "1", "--threads", "4", "app:app"]
