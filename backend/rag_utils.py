from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

# Load the embedding model once at startup
embed_model = SentenceTransformer("all-MiniLM-L6-v2")

def extract_chunks_from_pdf(file_bytes, chunk_size=500, overlap=50):
    reader = PdfReader(file_bytes)
    chunks = []
    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = " ".join(text.split())  # clean extra whitespace
        for i in range(0, len(text), chunk_size - overlap):
            chunk = text[i : i + chunk_size]
            if len(chunk) > 30:  # skip tiny trailing fragments
                chunks.append({"page": page_num, "content": chunk})
    return chunks

def get_embedding(text: str):
    return embed_model.encode(text).tolist()