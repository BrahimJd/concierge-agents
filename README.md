# Concierge Agents: Automated Web Knowledge Extraction & Retrieval

## 🎯 Overview

An intelligent multi-agent AI system that automates the extraction, summarization, and semantic organization of web content. Users submit URLs, and the system automatically scrapes articles, generates summaries, tags content thematically, creates vector embeddings, and enables conversational semantic search.

## ✨ Features

- **🌐 Automated Content Extraction**: Submit any URL and get clean, structured article content
- **📝 AI-Powered Summarization**: Instant summaries using Google Gemini LLM
- **🏷️ Thematic Tagging**: Automatic categorization and tagging of content
- **🔍 Semantic Search**: Natural language queries with vector similarity search
- **💾 Session Memory**: Personalized experience with per-user context tracking
- **📊 Observability**: Comprehensive logging and metrics for transparency
- **🤖 Multi-Agent Architecture**: Specialized agents working in harmony

## 🏗️ Architecture

### Multi-Agent System

```
┌─────────────────────────────────────────────────────────────┐
│                      ORCHESTRATOR                            │
│              (Workflow Coordination & Logging)               │
└──────────────────────┬──────────────────────────────────────┘
                       │
       ┌───────────────┼───────────────┬──────────────┐
       │               │               │              │
       ▼               ▼               ▼              ▼
┌──────────┐   ┌──────────┐   ┌──────────┐   ┌─────────────┐
│   Web    │   │   LLM    │   │ Embedding│   │  Session    │
│ Scraper  │   │  Agent   │   │  Agent   │   │  Memory     │
│  Agent   │   │          │   │          │   │  Agent      │
└──────────┘   └──────────┘   └──────────┘   └─────────────┘
     │               │               │              │
     └───────────────┴───────────────┴──────────────┘
                       │
                       ▼
              ┌────────────────┐
              │  Vector Store  │
              │  & Metadata    │
              └────────────────┘
```

### Agent Roles

1. **Web Scraper Agent**: Extracts clean text from URLs using newspaper3k + BeautifulSoup
2. **LLM Agent**: Summarizes content, generates tags, and answers queries using Gemini
3. **Embedding Agent**: Creates vector embeddings using sentence-transformers
4. **Session Memory Agent**: Tracks user context, preferences, and interaction history
5. **Orchestrator**: Coordinates workflow, manages errors, and provides observability

### Data Flow

```
User submits URL
    ↓
Web Scraper extracts content
    ↓
LLM Agent summarizes & tags
    ↓
Embedding Agent generates vectors
    ↓
Storage saves metadata + embeddings
    ↓
Session Memory updates user context
    ↓
User can query semantically
```

## 🚀 Setup & Installation

### Prerequisites

- Python 3.9+
- (Optional) Google Gemini API key for advanced LLM features

### Installation

1. Clone the repository:

```bash
git clone <repository-url>
cd "Agents Intensive - Capstone Project"
```

2. Create virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. (Optional) Set Gemini API key:

```bash
export GEMINI_API_KEY="your-api-key-here"
```

5. Run the server:

```bash
uvicorn app.main:app --reload
```

6. Access the API:

- Server: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

## 📡 API Endpoints

### POST `/submit_url`

Submit a URL for processing.

**Request:**

```json
{
  "url": "https://example.com/article",
  "user_id": "user123"
}
```

**Response:**

```json
{
  "status": "success",
  "article_id": "uuid-here",
  "url": "https://example.com/article",
  "summary": "Article summary here...",
  "tags": ["AI", "Technology", "Innovation"],
  "message": "Successfully processed article"
}
```

### GET `/search`

Perform semantic search.

**Request:**

```json
{
  "query": "What are the latest AI trends?",
  "user_id": "user123",
  "top_k": 5
}
```

**Response:**

```json
{
  "query": "What are the latest AI trends?",
  "results": [
    {
      "article_id": "uuid",
      "url": "https://...",
      "title": "Article Title",
      "summary": "Summary...",
      "tags": ["AI", "Trends"],
      "similarity_score": 0.92,
      "created_at": "2025-11-28T..."
    }
  ],
  "context_summary": "Based on your saved articles..."
}
```

### GET `/logs`

View agent activity logs for observability.

**Response:**

```json
[
  {
    "timestamp": "2025-11-28T...",
    "agent": "WebScraperAgent",
    "action": "scrape_url",
    "status": "success",
    "details": {...},
    "user_id": "user123"
  }
]
```

## 🛠️ Project Structure

```
app/
├── __init__.py
├── main.py                    # FastAPI entrypoint
├── agents/
│   ├── __init__.py
│   ├── web_scraper.py         # Content extraction agent
│   ├── llm_agent.py           # Summarization & tagging agent
│   ├── embedding_agent.py     # Vector embedding agent
│   ├── session_memory.py      # User context agent
│   └── orchestrator.py        # Central coordinator
├── models/
│   ├── __init__.py
│   ├── schemas.py             # Pydantic models
│   └── storage.py             # Metadata & vector storage
└── data/
    ├── logs/                  # Agent activity logs
    ├── articles_metadata.json # Persistent article storage
    └── embeddings.npy         # Vector embeddings
```

## 🎓 Key Agent Concepts Demonstrated

### 1. **LLM Agent**

- Uses Google Gemini for summarization and tagging
- Context-aware query answering
- Fallback to rule-based methods when API unavailable

### 2. **Tool Agents**

- Web scraping with multiple fallback strategies
- Vector embedding generation for semantic search
- Efficient batch processing

### 3. **Session Memory**

- Per-user context tracking
- Interaction history
- Tag-based preference learning
- Personalized recommendations

### 4. **Context Engineering**

- Dynamic prompt construction with user history
- Relevant article context injection
- Session-aware responses

### 5. **Observability/Logging**

- Comprehensive event logging
- Agent activity tracking
- Performance metrics
- Error monitoring

### 6. **Evaluation Metrics**

- Similarity scores for search results
- Word count tracking
- Processing success rates
- User engagement metrics

## 🎯 Design Decisions

### Why Multi-Agent Architecture?

- **Modularity**: Each agent has a single, clear responsibility
- **Extensibility**: Easy to add new agents or replace implementations
- **Testability**: Agents can be tested independently
- **Scalability**: Agents can be distributed across services

### Why These Technologies?

- **FastAPI**: Modern, async, automatic API docs
- **Sentence-Transformers**: High-quality embeddings, runs locally
- **Google Gemini**: State-of-art LLM with generous free tier
- **Newspaper3k**: Specialized for article extraction

### Storage Strategy

- In-memory storage with JSON persistence for demo
- Easy migration path to production databases (PostgreSQL, Pinecone, etc.)
- Numpy arrays for efficient vector operations

## 📊 Observability & Metrics

All agent actions are logged with:

- Timestamp
- Agent name
- Action performed
- Status (success/error)
- Detailed metadata
- User context

Logs are stored in `app/data/logs/agent.log` and accessible via the `/logs` endpoint.

## 🏆 Kaggle Competition Alignment

### Category 1: Pitch (30 points)

- ✅ Clear problem: Information overload, manual knowledge management
- ✅ Strong solution: Automated multi-agent extraction and semantic search
- ✅ User value: Time savings, organization, conversational access

### Category 2: Implementation (70 points)

- ✅ Multi-agent architecture with 5 specialized agents
- ✅ LLM agent using Gemini for summarization/tagging
- ✅ Tool agents (web scraping, embeddings)
- ✅ Session memory with personalization
- ✅ Context engineering with dynamic prompts
- ✅ Comprehensive observability and logging
- ✅ Evaluation metrics (similarity scores, success rates)
- ✅ Clean, documented, modular code

### Bonus Criteria (20 points)

- ✅ Gemini usage for LLM operations
- ✅ Deployment-ready FastAPI backend

## 📧 Contact

For questions or feedback, please open an issue on GitHub.

---
