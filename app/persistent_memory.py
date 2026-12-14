
import sqlite3

from pathlib import Path
from uuid import uuid4
from contextlib import contextmanager
from tempfile import TemporaryDirectory


BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "chat_history.db"


class PersistentMemory:

    def __init__(self, db_path=DB_PATH):

        self.db_path = Path(db_path)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.initialize_database()

    @contextmanager
    def get_connection(self):

        conn = sqlite3.connect(self.db_path)

        conn.row_factory = sqlite3.Row

        try:
            conn.execute("PRAGMA foreign_keys = ON")

            with conn:
                yield conn

        finally:
            conn.close()

    def initialize_database(self):

        with self.get_connection() as conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS conversation_history (
                    id INTEGER PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    question TEXT NOT NULL,
                    sql_query TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id)
                        REFERENCES sessions(session_id)
                        ON DELETE CASCADE
                )
            """)

            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_session_history
                ON conversation_history(session_id, id)
            """)

    # Create a new conversation session
    def create_session(self):

        session_id = str(uuid4())

        with self.get_connection() as conn:

            conn.execute("""
                INSERT INTO sessions (session_id)
                VALUES (?)
            """, (session_id,))

        return session_id

    # Save a conversation turn
    def add_turn(self, session_id, question, sql):

        with self.get_connection() as conn:

            conn.execute("""
                INSERT INTO conversation_history
                    (session_id, question, sql_query)
                VALUES (?, ?, ?)
            """, (session_id, question, sql))

    # Retrieve conversation history
    def get_history(self, session_id, max_turns=5):

        if max_turns < 1:
            raise ValueError("max_turns must be positive.")

        with self.get_connection() as conn:

            rows = conn.execute("""
                SELECT question, sql_query AS sql
                FROM conversation_history
                WHERE session_id = ?
                ORDER BY id DESC
                LIMIT ?
            """, (session_id, max_turns)).fetchall()

        return [
            dict(row) for row in reversed(rows)
        ]

    # NEW: Retrieve all conversation sessions
    def get_all_sessions(self):

        with self.get_connection() as conn:

            rows = conn.execute("""
                SELECT
                    s.session_id,
                    s.created_at,
                    COUNT(h.id) AS total_turns,
                    MAX(h.created_at) AS last_activity,

                    (
                        SELECT h2.question
                        FROM conversation_history h2
                        WHERE h2.session_id = s.session_id
                        ORDER BY h2.id DESC
                        LIMIT 1
                    ) AS last_question

                FROM sessions s

                LEFT JOIN conversation_history h
                    ON s.session_id = h.session_id

                GROUP BY
                    s.session_id,
                    s.created_at

                ORDER BY s.rowid DESC

            """).fetchall()

        return [
            dict(row) for row in rows
        ]

    # Clear conversation history
    def clear_history(self, session_id):

        with self.get_connection() as conn:

            conn.execute("""
                DELETE FROM conversation_history
                WHERE session_id = ?
            """, (session_id,))

    # Check whether a session exists
    def session_exists(self, session_id):

        with self.get_connection() as conn:

            row = conn.execute("""
                SELECT 1
                FROM sessions
                WHERE session_id = ?
            """, (session_id,)).fetchone()

        return row is not None

    # Delete a complete conversation session
    def delete_session(self, session_id):

        with self.get_connection() as conn:

            conn.execute("""
                DELETE FROM sessions
                WHERE session_id = ?
            """, (session_id,))

    # Delete all conversation sessions
    def delete_all_sessions(self):

        with self.get_connection() as conn:

            cursor = conn.execute("DELETE FROM sessions")
            return cursor.rowcount


if __name__ == "__main__":

    with TemporaryDirectory() as folder:

        test_db = Path(folder) / "test_history.db"

        memory = PersistentMemory(test_db)

        session_id = memory.create_session()

        assert memory.session_exists(session_id)

        memory.add_turn(
            session_id,
            "Show customers from Pune",
            "SELECT name FROM customers WHERE city = 'Pune';"
        )

        print("Session created:", session_id)

        recovered_memory = PersistentMemory(test_db)

        history = recovered_memory.get_history(
            session_id
        )

        print("\nRecovered conversation:")

        for turn in history:
            print(turn)

        assert len(history) == 1

        assert recovered_memory.session_exists(session_id)

        assert history[0]["question"] == (
            "Show customers from Pune"
        )

        # Test the new session-list method
        sessions = recovered_memory.get_all_sessions()

        assert len(sessions) == 1

        assert sessions[0]["session_id"] == session_id

        assert sessions[0]["total_turns"] == 1

        assert sessions[0]["last_question"] == (
            "Show customers from Pune"
        )

        print("\nSession verification: PASS")
        print("Persistence test: PASS")
        print("Session list test: PASS")

        # Test delete_all_sessions
        second_session = recovered_memory.create_session()
        recovered_memory.add_turn(second_session, "Count orders", "SELECT COUNT(*) FROM orders;")
        deleted = recovered_memory.delete_all_sessions()
        assert deleted == 2
        assert recovered_memory.get_all_sessions() == []
        assert recovered_memory.get_history(session_id) == []
        print("Delete all sessions test: PASS")
