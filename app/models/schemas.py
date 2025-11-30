"""
Pydantic schemas for request/response validation.
Ensures type safety and automatic API documentation.
"""
from pydantic import BaseModel, HttpUrl
from typing import List, Optional, Dict, Any
from datetime import datetime


class URLRequest(BaseModel):
    """Request to submit a URL for processing."""
    url: HttpUrl
    user_id: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://example.com/article",
                "user_id": "user123"
            }
        }


class SearchRequest(BaseModel):
    """Request for semantic search."""
    query: str
    user_id: str
    top_k: int = 5
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "What are the latest AI trends?",
                "user_id": "user123",
                "top_k": 5
            }
        }


class ArticleMetadata(BaseModel):
    """Metadata for a processed article."""
    article_id: str
    url: str
    title: Optional[str] = None
    summary: str
    tags: List[str]
    user_id: str
    created_at: datetime
    word_count: int
    
    
class SearchResult(BaseModel):
    """Single search result."""
    article_id: str
    url: str
    title: Optional[str]
    summary: str
    tags: List[str]
    similarity_score: float
    created_at: datetime


class SearchResponse(BaseModel):
    """Response for semantic search."""
    query: str
    results: List[SearchResult]
    context_summary: Optional[str] = None  # Generated from session memory
    
    
class ProcessingResponse(BaseModel):
    """Response after URL processing."""
    status: str
    article_id: str
    url: str
    summary: str
    tags: List[str]
    message: str


class LogEntry(BaseModel):
    """Single log entry for observability."""
    timestamp: datetime
    agent: str
    action: str
    status: str
    details: Dict[str, Any]
    user_id: Optional[str] = None
