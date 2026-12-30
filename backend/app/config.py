import os

DATABASE_URL = os.environ["DATABASE_URL"]
REDIS_URL = os.environ["REDIS_URL"]
FIREBASE_PROJECT_ID = os.getenv("FIREBASE_PROJECT_ID", "")
