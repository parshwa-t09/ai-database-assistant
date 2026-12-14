from collections import deque


class ConversationMemory:

    def __init__(self, max_turns=5):

        self.history = deque(maxlen=max_turns)

    def add_turn(self, question, sql):

        self.history.append({
            "question": question,
            "sql": sql
        })

    def get_history(self):

        return [turn.copy() for turn in self.history]

    def clear(self):

        self.history.clear()


if __name__ == "__main__":

    memory = ConversationMemory()

    memory.add_turn(
        "Show customers from Pune",
        "SELECT name FROM customers WHERE city = 'Pune';"
    )

    print("Conversation history:")

    for turn in memory.get_history():
        print(turn)

    print("Total turns:", len(memory.get_history()))