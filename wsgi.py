"""Entry point for gunicorn: gunicorn wsgi:app"""

from space import create_app

app = create_app()
