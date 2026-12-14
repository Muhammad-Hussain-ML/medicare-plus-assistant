"""Load the hospital brochure PDF, chunk it, embed it with Gemini and upload it to Qdrant."""
import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
import google.generativeai as genai

load_dotenv()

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

def get_embedding(text):
    result = genai.embed_content(
        model="models/gemini-embedding-001",
        content=text,
        task_type="retrieval_document"
    )
    return result["embedding"]

def ingest_pdf(pdf_path):
    print("Loading PDF...")
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()

    print("Splitting into chunks...")
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(documents)

    print(f"Total chunks: {len(chunks)}")

    if qdrant_client.collection_exists(COLLECTION_NAME):
        qdrant_client.delete_collection(COLLECTION_NAME)
    
    qdrant_client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=3072, distance=Distance.COSINE)
    )

    print("Generating embeddings and uploading...")
    points = []
    for i, chunk in enumerate(chunks):
        embedding = get_embedding(chunk.page_content)
        points.append({
            "id": i,
            "vector": embedding,
            "payload": {"text": chunk.page_content, "page": chunk.metadata.get("page", 0)}
        })

    from qdrant_client.models import PointStruct
    qdrant_client.upsert(
        collection_name=COLLECTION_NAME,
        points=[PointStruct(**p) for p in points]
    )

    print("Ingestion complete!")

if __name__ == "__main__":
    ingest_pdf("MediCare_Plus_Hospital_Brochure.pdf")