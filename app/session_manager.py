from uuid import uuid4

from app.memory import ConversationMemory


class SessionManager:

    def __init__(self):

        self.sessions = {}

    def create_session(self):

        session_id = str(uuid4())

        self.sessions[session_id] = (
            ConversationMemory(max_turns=5)
        )

        return session_id

    def get_memory(self, session_id):

        if session_id not in self.sessions:
            raise ValueError("Invalid session ID.")

        return self.sessions[session_id]

    def clear_session(self, session_id):

        memory = self.get_memory(session_id)

        memory.clear()

    def delete_session(self, session_id):

        if session_id not in self.sessions:
            raise ValueError("Invalid session ID.")

        del self.sessions[session_id]

    def total_sessions(self):

        return len(self.sessions)


if __name__ == "__main__":

    manager = SessionManager()

    session_a = manager.create_session()
    session_b = manager.create_session()

    memory_a = manager.get_memory(session_a)
    memory_b = manager.get_memory(session_b)

    memory_a.add_turn(
        "Show customers from Pune",
        "SELECT name FROM customers WHERE city = 'Pune';"
    )

    memory_b.add_turn(
        "Show expensive products",
        "SELECT product_name FROM products ORDER BY price DESC;"
    )

    print("Session A:", session_a)
    print("History A:", memory_a.get_history())

    print("\nSession B:", session_b)
    print("History B:", memory_b.get_history())

    print("\nTotal sessions:", manager.total_sessions())

    assert memory_a is not memory_b

    print("Session isolation test: PASS")