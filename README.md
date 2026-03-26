# Saved Insights

A multi-agent backend system that processes web articles and enables semantic search over extracted content. Users submit URLs, the system scrapes and summarizes articles, generates embeddings, and stores metadata for retrieval.

## Features

- URL submission and content extraction from web pages
- Article summarization and automatic tagging using Google Gemini API
- Vector embeddings for semantic search using sentence-transformers
- Per-user session memory and interaction tracking
- Activity logging for all agent operations
- RESTful API with automated OpenAPI documentation

## Architecture

The system uses five specialized agents coordinated by an orchestrator:

1. **Web Scraper** - Extracts text from URLs using newspaper3k and BeautifulSoup
2. **LLM Agent** - Summarizes articles and generates tags using Google Gemini
3. **Embedding Agent** - Creates 768-dimensional vector embeddings using Gemini's embedding model
4. **Session Memory** - Maintains per-user context and interaction history
5. **Orchestrator** - Coordinates workflow, handles errors, and logs all operations

When a URL is submitted, the Web Scraper extracts content, the LLM Agent generates a summary and tags, the Embedding Agent creates vectors for semantic search, and the Orchestrator logs the operation and updates session memory.

## Setup

### Requirements

- Python 3.9+
- Google Gemini API key (optional)

### Installation

```bash
git clone <repository-url>
cd "Agents Intensive - Capstone Project"
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Running the Server

```bash
export GEMINI_API_KEY="your-api-key"
uvicorn app.main:app --reload
```

Access the API at `http://localhost:8000` and view interactive docs at `http://localhost:8000/docs`

## API Endpoints

**POST `/submit_url`** - Submit a URL for processing

```json
{
  "url": "https://example.com/article",
  "user_id": "user123"
}
```

Returns article ID, summary, tags, and metadata.

**GET `/search`** - Semantic search over submitted articles

```json
{
  "query": "What are the latest AI trends?",
  "user_id": "user123",
  "top_k": 5
}
```

Returns ranked results with similarity scores.

**GET `/logs`** - View agent activity logs

## Project Structure

```
app/
├── main.py              # FastAPI application
├── agents/
│   ├── web_scraper.py   # URL content extraction
│   ├── llm_agent.py     # Summarization and tagging
│   ├── embedding_agent.py  # Vector embeddings
│   ├── session_memory.py   # User context tracking
│   └── orchestrator.py      # Workflow coordination
├── models/
│   ├── schemas.py       # Pydantic models for validation
│   └── storage.py       # Metadata and embedding storage
└── data/
    └── logs/            # Agent activity logs
```

## Implementation Details

- Uses JSON file storage for metadata and NumPy arrays for embeddings
- All agent actions are logged with timestamps and status
- Semantic search uses cosine similarity over sentence-transformer embeddings
- Session memory tracks user interactions and article history
- Graceful fallbacks when external APIs are unavailable
