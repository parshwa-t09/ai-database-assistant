from contextlib import asynccontextmanager

from fastapi.middleware.cors import CORSMiddleware

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.persistent_memory import PersistentMemory
from app.session_memory import SessionMemory
from app.ai_assistant import ask_question
from app.connection_pool import pool

@asynccontextmanager
async def lifespan(app: FastAPI):
    pool.open(wait=True, timeout=10)
    yield
    pool.close()


app = FastAPI(
    title="AI Database Assistant",
    description="An AI-powered assistant for querying business databases using natural language.",
    version="1.0.0",
    lifespan=lifespan
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
storage = PersistentMemory()



from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=36, max_length=36)
    question: str = Field(min_length=1, max_length=2000)

    @field_validator("session_id", "question")
    @classmethod
    def reject_blank_values(cls, value: str):
        if not value.strip():
            raise ValueError("Value cannot be blank.")
        return value.strip()



@app.on_event("startup")
async def startup_event():
    await pool.open(wait=True, timeout=10)


@app.on_event("shutdown")
async def shutdown_event():
    await pool.close()


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "AI Database Assistant API is running"
    }


@app.post("/sessions")
def create_session():
    try:
        session_id = storage.create_session()

        return {
            "status": "success",
            "session_id": session_id,
            "message": "New conversation session created."
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Unable to create conversation session."
        ) from e

@app.get("/sessions")
def get_all_sessions():
    try:
        sessions = storage.get_all_sessions()

        return {
            "status": "success",
            "total_sessions": len(sessions),
            "sessions": sessions
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve conversations."
        )

@app.get("/sessions")
def get_all_sessions():
    try:
        sessions = storage.get_all_sessions()

        return {
            "status": "success",
            "total_sessions": len(sessions),
            "sessions": sessions
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve conversations."
        )


@app.get("/sessions/{session_id}/history")
def get_session_history(session_id: str):
    if not storage.session_exists(session_id):
        raise HTTPException(
            status_code=404,
            detail="Invalid session ID."
        )

    try:
        history = storage.get_history(
            session_id,
            max_turns=100
        )

        return {
            "status": "success",
            "session_id": session_id,
            "total_turns": len(history),
            "history": history
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve conversation history."
        ) from e

@app.delete("/sessions")
def delete_all_sessions():
    try:
        deleted_count = storage.delete_all_sessions()

        return {
            "status": "success",
            "deleted_sessions": deleted_count,
            "message": "All conversation sessions deleted successfully."
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Unable to delete all conversation sessions."
        ) from e


@app.delete("/sessions/{session_id}")
def delete_session(session_id: str):
    if not storage.session_exists(session_id):
        raise HTTPException(
            status_code=404,
            detail="Invalid session ID."
        )

    try:
        storage.delete_session(session_id)

        return {
            "status": "success",
            "session_id": session_id,
            "message": "Conversation session deleted successfully."
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Unable to delete conversation session."
        ) from e


    try:
        history = storage.get_history(session_id, max_turns=100)

        return {
            "status": "success",
            "session_id": session_id,
            "total_turns": len(history),
            "history": history
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve conversation history."
        ) from e


@app.post("/chat")
def chat(request: ChatRequest):
    if not storage.session_exists(request.session_id):
        raise HTTPException(
            status_code=404,
            detail="Invalid session ID."
        )

    memory = SessionMemory(storage, request.session_id)

    result = ask_question(request.question, memory)

    if result["status"] == "error":
        raise HTTPException(
            status_code=500,
            detail=result["answer"]
        )

    return result
