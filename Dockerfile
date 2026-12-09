# SPACE container image: Python 3.12 + gunicorn, same image CI tests and Cloud Run runs

# Small official Python base image
FROM python:3.12-slim

# Don't write .pyc files; print logs immediately
ENV PYTHONDONTWRITEBYTHECODE=1 PYTHONNUNBUFFERED=1

# All app files live in /app inside the containers
WORKDIR /app

# Install dependencies first so Docker can cache this layer between builds
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy only the app code
COPY space ./space
COPY wsgi.py .

# Cloud Run sets PORT default to 8080 for local runs. Production mode requires SECRET_KEY.
ENV PORT=8080 APP_ENV=production

# Start the app with gunicorn: 2 worker process, 4 threads each
CMD ["sh", "-c", "exec gunicorn --bind :$PORT --workers 2 --threads 4 wsgi:app"]

