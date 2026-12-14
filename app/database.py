import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def get_connection():
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        connect_timeout=5
    )


def test_connection():
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT current_database(), current_user;"
                )

                result = cursor.fetchone()

                print("Database connection successful!")
                print("Database:", result[0])
                print("User:", result[1])

    except (psycopg.Error, KeyError) as e:
        print("Database connection failed.")
        print("Error:", type(e).__name__)


if __name__ == "__main__":
    test_connection()
