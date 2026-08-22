import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

DATABASE = os.path.join(BASE_DIR, "globetrotter.db")

SECRET_KEY = "globetrotter-secret-key-2026"

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")