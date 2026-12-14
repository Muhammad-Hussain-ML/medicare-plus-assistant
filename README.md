# MediCare Plus: AI Hospital Assistant (RAG API)

A retrieval-augmented hospital assistant that answers patient questions from the hospital's own documents, refuses to give medical advice, and books appointments with email OTP verification.

Built with **FastAPI · Google Gemini · Qdrant · LangChain**.

> **Live demo (front end):** [muhammad-hussain-ml.github.io/chatbot-UI](https://muhammad-hussain-ml.github.io/chatbot-UI) · front-end code: [chatbot-UI](https://github.com/Muhammad-Hussain-ML/chatbot-UI)
>
> MediCare Plus is a **fictional hospital**. All doctors, services and documents in this repo are made-up demo data.

---

## Features

- **Grounded answers (RAG).** The hospital brochure is chunked, embedded with Gemini embeddings and stored in Qdrant. Each question retrieves the most relevant chunks, and Gemini answers **only** from that context. If the answer isn't in the documents, it says so instead of guessing.
- **Safety guardrails.** Requests for diagnosis, prescriptions or dosages are refused before the LLM is ever called. Off-topic questions are politely declined.
- **Conversation memory.** The client sends the chat history, so follow-up questions work.
- **Appointment booking.** A step-by-step flow (name → doctor → date → time → email), confirmed with a **6-digit email OTP**. OTPs are generated with `secrets`, expire after 10 minutes and lock after 5 wrong attempts. A confirmation email is sent once the booking is verified.
- **Source transparency.** Every answer returns the document chunks it was based on.

## Architecture

```mermaid
flowchart LR
    U[Patient<br/>web UI] -->|POST /chat| API[FastAPI]
    API --> G{Guardrails}
    G -->|medical advice / off-topic| R[Safe refusal]
    G -->|allowed| E[Gemini embedding]
    E --> Q[(Qdrant<br/>vector DB)]
    Q -->|top-k chunks| L[Gemini 2.5 Flash<br/>grounded prompt]
    L --> API
    U -->|POST /book/*| B[Booking flow]
    B --> O[OTP + Gmail SMTP]

    PDF[Hospital PDF] -->|ingest.py: chunk + embed| Q
```

## API

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Health check |
| `POST` | `/chat` | Ask a question: `{"query": "...", "chat_history": [{"role": "user", "content": "..."}]}` |
| `POST` | `/book/start` | Start a booking session and get a `session_id` |
| `POST` | `/book/process` | Send the next booking answer: `{"session_id": "...", "user_input": "..."}` |
| `POST` | `/book/cancel` | Cancel a booking session |

Interactive docs are available at `/docs` once the server is running.

## Quick start

```bash
git clone https://github.com/Muhammad-Hussain-ML/medicare-plus-assistant.git
cd medicare-plus-assistant
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env          # then fill in your own keys
python ingest.py              # load the brochure into Qdrant (run once)
uvicorn main:app --reload     # API on http://127.0.0.1:8000
streamlit run app.py          # optional Streamlit chat UI
```

You need a free [Gemini API key](https://aistudio.google.com/app/apikey), a free [Qdrant Cloud](https://cloud.qdrant.io) cluster, and a Gmail [app password](https://myaccount.google.com/apppasswords) for the OTP emails.

## Project structure

```
main.py          FastAPI app and endpoints
rag.py           retrieval (Qdrant) + grounded generation (Gemini)
ingest.py        PDF → chunks → embeddings → Qdrant
guardrails.py    medical-advice and scope checks
booking.py       appointment booking state machine
otp.py           OTP generation/verification and emails
app.py           Streamlit chat UI (alternative front end)
```

## Design decisions

- **Guardrails before the LLM.** Unsafe requests never reach the model, which saves cost and makes refusals predictable.
- **Strict grounding prompt.** The model must answer from retrieved context or admit it doesn't know, which keeps it from inventing doctors, prices or timings.
- **Stateless chat API.** The client holds the conversation history, so the API scales horizontally without session storage for chat.

## Limitations and next steps

This is a demo, so some production pieces are intentionally simple:

- Booking sessions and OTPs are kept **in memory**. Production would use Redis or a database.
- Guardrails are **keyword-based**. An LLM or classifier-based intent check would catch more phrasings.
- CORS is open to all origins for the demo front end.
- Next: evaluation set for retrieval quality, streaming responses, Docker image, multilingual support (Arabic / Urdu).

---

Built by **Muhammad Hussain**, AI/ML Engineer · [LinkedIn](https://www.linkedin.com/in/muhammad-hussain131/)
