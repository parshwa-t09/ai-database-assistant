import os
from pathlib import Path

from dotenv import load_dotenv
from psycopg_pool import ConnectionPool

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


pool = ConnectionPool(
    kwargs={
        "host": os.environ["DB_HOST"],
        "port": os.environ["DB_PORT"],
        "dbname": os.environ["DB_NAME"],
        "user": os.environ["DB_USER"],
        "password": os.environ["DB_PASSWORD"],
        "connect_timeout": 5
    },
    min_size=2,
    max_size=5,
    timeout=10,
    open=False
)


def test_pool():
    try:
        pool.open(wait=True, timeout=10)

        for i in range(5):
            with pool.connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT pg_backend_pid();")
                    result = cursor.fetchone()

                    print(f"Request {i + 1}: Connection ID {result[0]}")

        print("Connection pool working successfully!")

    finally:
        pool.close()


if __name__ == "__main__":
    test_pool()