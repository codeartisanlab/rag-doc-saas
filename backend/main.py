from sqlalchemy import text
from database import engine, Base
import models

# Enable pgvector extension and create tables on startup
with engine.connect() as conn:
    conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    conn.commit()

Base.metadata.create_all(bind=engine)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="RAG Document Q&A SaaS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "ok", "message": "FastAPI RAG backend is running"}


# Upload file api
from fastapi import UploadFile, File, Depends
from sqlalchemy.orm import Session
from io import BytesIO
from database import get_db
from rag_utils import extract_chunks_from_pdf, get_embedding

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)):
    contents = await file.read()
    chunks = extract_chunks_from_pdf(BytesIO(contents))

    doc = models.Document(filename=file.filename)
    db.add(doc)
    db.commit()
    db.refresh(doc)

    for item in chunks:
        embedding = get_embedding(item["content"])
        db_chunk = models.DocumentChunk(
            document_id=doc.id,
            content=item["content"],
            page_number=item["page"],
            embedding=embedding,
        )
        db.add(db_chunk)

    db.commit()
    return {"document_id": doc.id, "filename": doc.filename, "chunks_created": len(chunks)}


# MOdify respose with GROQ AI
import os
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel

load_dotenv()
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

class QuestionRequest(BaseModel):
    document_id: int
    question: str

@app.post("/ask")
def ask_question(req: QuestionRequest, db: Session = Depends(get_db)):
    # 1. Embed the user's question
    q_embedding = get_embedding(req.question)

    # 2. Find top 3 most similar chunks in pgvector
    chunks = (
        db.query(models.DocumentChunk)
        .filter(models.DocumentChunk.document_id == req.document_id)
        .order_by(models.DocumentChunk.embedding.cosine_distance(q_embedding))
        .limit(3)
        .all()
    )

    if not chunks:
        return {"answer": "No relevant content found in this document.", "sources": []}

    # 3. Build context and call Groq AI
    context = "\n\n".join([f"[Page {c.page_number}]: {c.content}" for c in chunks])
    prompt = (
        f"Answer the question using ONLY the context below. "
        f"If the answer isn't in the context, say you don't know.\n\n"
        f"Context:\n{context}\n\nQuestion: {req.question}"
    )

    chat_completion = groq_client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model="openai/gpt-oss-20b",
    )

    return {
        "answer": chat_completion.choices[0].message.content,
        "sources": [{"page": c.page_number, "snippet": c.content[:120] + "..."} for c in chunks],
    }