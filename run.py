"""
MatsyaLink — Development Entry Point
Run with: python run.py
For production use wsgi.py with gunicorn.
"""

from app import create_app
from app.extensions import socketio

app = create_app()

if __name__ == "__main__":
    socketio.run(
        app,
        host="0.0.0.0",
        port=5000,
        debug=app.config["DEBUG"],
        use_reloader=True,
        log_output=True,
    )
