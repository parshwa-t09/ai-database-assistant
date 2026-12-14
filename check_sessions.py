
import sqlite3

connection = sqlite3.connect("data/chat_history.db")

query = """
SELECT
    s.session_id,
    COUNT(h.id),
    MAX(h.question)
FROM sessions s
LEFT JOIN conversation_history h
    ON s.session_id = h.session_id
GROUP BY s.session_id
ORDER BY s.rowid DESC
"""

rows = connection.execute(query).fetchall()

for session_id, turns, last_question in rows:
    print("Session ID:", session_id)
    print("Turns:", turns)
    print("Last question:", last_question)
    print("-" * 40)

connection.close()
