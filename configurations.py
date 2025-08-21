from pymongo import MongoClient
from pymongo.server_api import ServerApi
import certifi
import os


MONGO_URI = "mongodb://localhost:27017/"

client = MongoClient(
    MONGO_URI,
    server_api=ServerApi("1"),
)

# Proactive connectivity check to surface clear errors early (avoids opaque 500s)
DB_STARTUP_PING_ERROR = None
try:
    client.admin.command("ping")
except Exception as exc:
    # Do not crash the app at import time; expose via /health/db instead
    DB_STARTUP_PING_ERROR = str(exc)

db = client["mydatabase"]
collection = db["tasks"]  # ✅ use tasks collection
