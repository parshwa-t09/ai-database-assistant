class SessionMemory:

    def __init__(self, storage, session_id):

        if not storage.session_exists(session_id):
            raise ValueError("Invalid session ID.")

        self.storage = storage
        self.session_id = session_id

    def get_history(self):

        return self.storage.get_history(
            self.session_id,
            max_turns=5
        )

    def add_turn(self, question, sql):

        self.storage.add_turn(
            self.session_id,
            question,
            sql
        )

    def clear(self):

        self.storage.clear_history(
            self.session_id
        )