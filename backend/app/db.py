import os
import psycopg
from dotenv import load_dorenv

load_dorenv()
DATABASE_URL = os.getenv("DATABASE_URL")

def test_connection():
    try:
        with psycopg.connect(DATABASE_URL) as conn:
            return True
    except Exception as e:
        print(f"Database connection failed: {e}")
        return False