"""MediCare Plus hospital assistant: FastAPI entry point."""
import logging
import uuid
from typing import List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from booking import booking_sessions, process_booking, start_booking
from guardrails import check_guardrails
from rag import generate_response

load_dotenv()
logger = logging.getLogger("medicare")

app = FastAPI(title="MediCare Plus Hospital Chatbot API")

# Demo setting: allow any origin so the static front end can call the API.
# Restrict this to your own domain in production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    query: str
    chat_history: Optional[List[Message]] = []


class BookingStartRequest(BaseModel):
    session_id: Optional[str] = None


class BookingProcessRequest(BaseModel):
    session_id: str
    user_input: str


@app.get("/")
def root():
    return {"message": "MediCare Plus Chatbot API is running"}


@app.post("/chat")
def chat(request: ChatRequest):
    """Answer a question from the hospital knowledge base, after the guardrail check."""
    guardrail_result = check_guardrails(request.query)
    if guardrail_result["blocked"]:
        return {"answer": guardrail_result["response"], "source_chunks": [], "blocked": True}

    try:
        history = [msg.model_dump() for msg in request.chat_history or []]
        result = generate_response(request.query, history)
    except Exception:
        logger.exception("Chat request failed")
        raise HTTPException(status_code=500, detail="The assistant is unavailable right now. Please try again.")

    return {"answer": result["answer"], "source_chunks": result["source_chunks"], "blocked": False}


@app.post("/book/start")
def book_start(request: BookingStartRequest):
    session_id = request.session_id or str(uuid.uuid4())
    return {"session_id": session_id, "message": start_booking(session_id)}


@app.post("/book/process")
def book_process(request: BookingProcessRequest):
    result = process_booking(request.session_id, request.user_input)
    return {"session_id": request.session_id, "message": result["message"], "done": result["done"]}


@app.post("/book/cancel")
def book_cancel(request: BookingStartRequest):
    if request.session_id and booking_sessions.pop(request.session_id, None) is not None:
        return {"message": "Booking cancelled successfully."}
    return {"message": "No active booking session found."}
