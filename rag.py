"""Retrieval-augmented generation: Qdrant search + Gemini answer grounded in hospital documents."""
import logging
import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
import google.generativeai as genai

load_dotenv()
logger = logging.getLogger("medicare")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTION_NAME = os.getenv("COLLECTION_NAME")

genai.configure(api_key=GEMINI_API_KEY)

qdrant_client = QdrantClient(
    url=QDRANT_URL,
    api_key=QDRANT_API_KEY,
    timeout=60
)

def get_query_embedding(text):
    result = genai.embed_content(
        model="models/gemini-embedding-001",
        content=text,
        task_type="retrieval_query"
    )
    return result["embedding"]

def retrieve_context(query, top_k=3):
    query_embedding = get_query_embedding(query)
    results = qdrant_client.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_embedding,
        limit=top_k
    )
    context_chunks = [r.payload["text"] for r in results]
    logger.debug("Retrieved %d chunks", len(context_chunks))
    return context_chunks

def generate_response(query, chat_history=None):
    context_chunks = retrieve_context(query)
    context = "\n\n".join(context_chunks)

    history_text = ""
    for msg in chat_history or []:
        role = msg.get("role", "")
        content = msg.get("content", "")
        history_text += f"{role}: {content}\n"

    prompt = f"""You are a helpful assistant for MediCare Plus Hospital.
Answer ONLY based on the context provided below. 
If the answer is not in the context, say: "I'm sorry, I don't have that information. Please contact our staff directly."
Do NOT make up any information.

Context:
{context}

Conversation History:
{history_text}

Patient: {query}
Assistant:"""

    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    
    return {
        "answer": response.text,
        "source_chunks": context_chunks
    }