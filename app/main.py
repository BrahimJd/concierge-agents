"""
FastAPI Multi-Agent Concierge System

Provides endpoints for URL submission, semantic search, and observability.
Orchestrates multiple AI agents for web content extraction, summarization, and retrieval.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Optional
import os
from dotenv import load_dotenv

# Load environment variables FIRST before any other imports
load_dotenv()

# Verify API key is set
if not os.getenv("GEMINI_API_KEY"):
    raise RuntimeError("GEMINI_API_KEY not found in environment variables. Please set it in .env file")

# NOW import after env is loaded
from app.agents.orchestrator import Orchestrator
from app.models.schemas import URLRequest, SearchRequest, SearchResponse

# Initialize FastAPI app
app = FastAPI(
    title="Multi-Agent Concierge System",
    description="Automated web content extraction, summarization, and semantic retrieval",
    version="1.0.0"
)

# Add CORS middleware for browser extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your extension ID
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize orchestrator
orchestrator = Orchestrator()


@app.get("/")
async def root():
    """
    Health check and API information endpoint.
    """
    return {
        "status": "running",
        "message": "Multi-Agent Concierge System",
        "endpoints": {
            "submit_url": "POST /submit_url - Submit a URL for processing",
            "search": "GET /search - Semantic search across stored content",
            "logs": "GET /logs - View system logs"
        },
        "docs": "/docs"
    }


@app.post("/submit_url")
async def submit_url(request: URLRequest):
    """
    Accepts a URL, triggers agent workflow: scrape, summarize, tag, embed, store.
    
    Args:
        request: URLRequest containing url and user_id
        
    Returns:
        Processing result with summary, tags, and metadata
    """
    try:
        result = await orchestrator.process_url(str(request.url), request.user_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing URL: {str(e)}")


@app.get("/search")
async def search(
    query: str = Query(..., description="Search query"),
    user_id: str = Query(..., description="User identifier")
):
    """
    Semantic search using embeddings and session memory.
    
    Args:
        query: Natural language search query
        user_id: User identifier for session context
        
    Returns:
        SearchResponse with relevant articles and metadata
    """
    try:
        response = await orchestrator.semantic_search(query, user_id)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error performing search: {str(e)}")


@app.delete("/delete_article")
async def delete_article(
    url: str = Query(..., description="URL of article to delete"),
    user_id: str = Query(..., description="User identifier")
):
    """
    Delete an article from storage.
    
    Args:
        url: URL of the article to delete
        user_id: User identifier
        
    Returns:
        Success message
    """
    try:
        # Find article ID by URL
        storage = orchestrator.storage
        article_id = None
        for aid, article in storage.articles.items():
            if article.get("url") == url:
                article_id = aid
                break
        
        if article_id:
            storage.delete_article(article_id)
            return {"status": "success", "message": "Article deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Article not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting article: {str(e)}")


@app.get("/logs")
async def get_logs(limit: int = Query(50, description="Number of logs to retrieve")):
    """
    Returns recent agent logs for observability.
    
    Args:
        limit: Maximum number of log entries to return
        
    Returns:
        List of recent log entries
    """
    try:
        logs = orchestrator.get_logs()
        return {"logs": logs[-limit:], "total": len(logs)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving logs: {str(e)}")


@app.get("/health")
async def health_check():
    """
    System health check endpoint.
    """
    return {
        "status": "healthy",
        "agents": {
            "web_scraper": "active",
            "llm_agent": "active",
            "embedding_agent": "active",
            "session_memory": "active",
            "orchestrator": "active"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)