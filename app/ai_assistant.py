from app.sql_generator import generate_sql
from app.sql_executor import execute_sql
from app.response_generator import generate_response
from app.connection_pool import pool
from app.question_rewriter import rewrite_question
from app.persistent_memory import PersistentMemory
from app.session_memory import SessionMemory


def ask_question(question: str, memory=None):

    if not question.strip():
        return {
            "status": "error",
            "answer": "Please enter a question."
        }

    try:

        # Step 1: Retrieve conversation history
        history = (
            memory.get_history()
            if memory is not None
            else []
        )

        # Step 2: Rewrite contextual question
        rewritten_question = rewrite_question(
            question, history
        )

        # Step 3: Generate SQL
        generated = generate_sql(rewritten_question)

        if generated.status != "success":
            return {
                "status": generated.status,
                "answer": generated.reason
            }

        # Step 4: Validate and execute SQL
        result = execute_sql(generated.sql)

        if result["status"] != "success":
            return {
                "status": result["status"],
                "answer": result["message"]
            }

        # Step 5: Generate readable response
        answer = generate_response(result)

        # Step 6: Save successful conversation
        if memory is not None:
            memory.add_turn(
                rewritten_question,
                generated.sql
            )

        return {
            "status": "success",
            "question": question,
            "rewritten_question": rewritten_question,
            "sql": generated.sql,
            "answer": answer,
            "data": result
        }

    except Exception as e:

        return {
            "status": "error",
            "answer": "Unable to process the question.",
            "error_type": type(e).__name__
        }


if __name__ == "__main__":

    try:

        storage = PersistentMemory()

        print("AI Database Assistant")

        print("\n1. Create new conversation")
        print("2. Resume previous conversation")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":

            session_id = storage.create_session()

            print("\nNew session created.")

        elif choice == "2":

            session_id = input(
                "Enter your previous session ID: "
            ).strip()

            if not storage.session_exists(session_id):

                print("Invalid session ID.")
                raise SystemExit(1)

            print("\nPrevious session recovered.")

        else:

            print("Invalid choice.")
            raise SystemExit(1)

        memory = SessionMemory(
            storage,
            session_id
        )

        pool.open(wait=True, timeout=10)

        print("\nSession ID:", session_id)

        print(
            "Previous context turns:",
            len(memory.get_history())
        )

        print("\nType 'exit' to stop.")
        print("Type 'clear' to clear conversation history.")

        while True:

            question = input(
                "\nAsk your business question: "
            ).strip()

            if question.lower() == "exit":
                break

            if question.lower() == "clear":

                memory.clear()

                print("Conversation history cleared.")

                continue

            result = ask_question(question, memory)

            if "rewritten_question" in result:

                print("\nRewritten Question:")

                print(result["rewritten_question"])

            print("\nAnswer:")

            print(result["answer"])

            if result["status"] == "success":

                print("\nGenerated SQL:")

                print(result["sql"])

            elif "error_type" in result:

                print("Error:", result["error_type"])

    except (KeyboardInterrupt, EOFError):

        print("\nAssistant stopped.")

    finally:

        pool.close()