
from app.persistent_memory import PersistentMemory

storage = PersistentMemory()

sessions = storage.get_all_sessions()

print("Total sessions:", len(sessions))

for session in sessions:
    print("-" * 50)
    print("Session ID:", session["session_id"])
    print("Created:", session["created_at"])
    print("Total turns:", session["total_turns"])
    print("Last question:", session["last_question"])
