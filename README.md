# RAG Doc SaaS

A Retrieval-Augmented Generation (RAG) Document Q&A system that enables intelligent question-answering over PDF documents using vector embeddings and AI-powered responses.

## Features

- **PDF Upload**: Upload PDF documents for indexing and analysis
- **Vector Embeddings**: Automatic extraction and embedding of document chunks using sentence transformers
- **Semantic Search**: Find relevant content using cosine similarity search with pgvector
- **AI-Powered Answers**: Generate contextual answers using Groq AI with the best matching document chunks
- **Source Attribution**: Each answer includes page numbers and content snippets for verification
- **CORS Enabled**: Frontend-friendly API with cross-origin resource sharing configured

## Tech Stack

**Backend:**
- FastAPI for the REST API
- SQLAlchemy as the ORM
- PostgreSQL with pgvector extension for vector storage and similarity search
- Sentence Transformers for text embeddings
- Groq API for AI-powered question answering
- PyPDF for PDF text extraction

**Frontend:**
- Bootstrap 5.3.9 for UI components

**Database:**
- PostgreSQL 16 with pgvector extension (via Docker)

## Project Structure

```
rag-doc-saas/
├── backend/
│   ├── main.py           # FastAPI application and endpoints
│   ├── models.py         # SQLAlchemy database models
│   ├── database.py       # Database configuration and session management
│   ├── rag_utils.py      # RAG utilities (PDF extraction, embeddings)
│   └── requirements.txt   # Python dependencies
├── frontend/             # Frontend application
├── docker-compose.yml    # Docker Compose configuration for PostgreSQL
└── package.json          # Node.js dependencies
```

## Setup Instructions

### Prerequisites

- Python 3.8+
- Node.js 14+
- Docker and Docker Compose
- Groq API Key ([Get one from Groq](https://console.groq.com))

### Database Setup

Start the PostgreSQL database with pgvector:

```bash
docker-compose up -d
```

This will start a PostgreSQL 16 instance with pgvector extension on port 5433.

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file with your Groq API key:
```
GROQ_API_KEY=your_api_key_here
```

5. Start the FastAPI server:
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

The frontend will be available at `http://localhost:3000`

## API Endpoints

### Health Check
```
GET /health
```
Returns the status of the RAG backend.

**Response:**
```json
{
  "status": "ok",
  "message": "FastAPI RAG backend is running"
}
```

### Upload PDF
```
POST /upload
```
Upload a PDF file for indexing.

**Request:**
- `file`: PDF file (multipart/form-data)

**Response:**
```json
{
  "document_id": 1,
  "filename": "document.pdf",
  "chunks_created": 25
}
```

### Ask Question
```
POST /ask
```
Ask a question about an uploaded document.

**Request:**
```json
{
  "document_id": 1,
  "question": "What is the main topic of this document?"
}
```

**Response:**
```json
{
  "answer": "The document primarily discusses...",
  "sources": [
    {
      "page": 2,
      "snippet": "Content snippet from page 2..."
    }
  ]
}
```

## How It Works

1. **Document Upload**: When a PDF is uploaded, the system extracts text from all pages
2. **Chunking**: The extracted text is split into overlapping chunks (500 characters with 50-character overlap)
3. **Embedding**: Each chunk is converted to a vector embedding using the `all-MiniLM-L6-v2` model
4. **Storage**: Chunks and embeddings are stored in PostgreSQL with pgvector
5. **Question Processing**: When a user asks a question:
   - The question is converted to an embedding
   - The 3 most similar chunks are found using cosine similarity
   - The question and relevant chunks are sent to Groq AI
   - Groq generates a contextual answer based only on the provided context
   - Sources are returned with the answer

## Environment Variables

Create a `.env` file in the backend directory:

```
GROQ_API_KEY=your_groq_api_key_here
DATABASE_URL=postgresql://rag_user:rag_password@localhost:5433/rag_db
```

## Development

### Running Tests

Currently, no automated tests are configured. Tests can be added using pytest.

### Database Migrations

The application uses SQLAlchemy to automatically create tables on startup. Manual migration tools are not currently configured.

## Troubleshooting

**Issue: "No module named 'sentence_transformers'"**
- Solution: Ensure all dependencies in `requirements.txt` are installed: `pip install -r requirements.txt`

**Issue: PostgreSQL connection fails**
- Solution: Ensure Docker Compose is running: `docker-compose up -d`
- Check the database credentials in `.env` match those in `docker-compose.yml`

**Issue: "GROQ_API_KEY not found"**
- Solution: Create a `.env` file in the backend directory with your Groq API key

## Performance Considerations

- The embedding model (`all-MiniLM-L6-v2`) is loaded once at startup and reused for all requests
- Large PDF files may take time to process during upload
- The pgvector cosine similarity search is indexed for optimal performance
- Currently retrieving the top 3 most similar chunks per question (configurable in `main.py`)

## Future Enhancements

- User authentication and document ownership
- Support for additional file formats (DOCX, TXT, etc.)
- Configurable chunk size and overlap parameters
- Multiple vector model options
- Document metadata and tagging
- Conversation history and multi-turn Q&A
- API rate limiting and usage analytics

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## Support

For issues and questions, please open an issue on the GitHub repository.
