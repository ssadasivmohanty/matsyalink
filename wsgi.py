"""
MatsyaLink — Production WSGI Entry Point
Used by gunicorn on Render.com:
  gunicorn wsgi:application --worker-class eventlet -w 1 --bind 0.0.0.0:$PORT
"""

from app import create_app
from app.extensions import socketio

app = create_app()
application = app
