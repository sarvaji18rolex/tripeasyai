"""
WSGI entry point for production deployment.
Usage: gunicorn wsgi:application
"""
from app import create_app
from config import Config

application = create_app(Config)
app = application  # alias

if __name__ == "__main__":
    application.run()
