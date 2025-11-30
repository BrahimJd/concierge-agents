"""
Orchestrator: Coordinates all agents and manages workflow.
Central coordination point for multi-agent system.
Design choice: Async workflow with comprehensive logging for observability.
"""
import logging
from datetime import datetime
from typing import Dict, List
from app.agents.web_scraper import WebScraperAgent
from app.agents.llm_agent import LLMAgent
from app.agents.embedding_agent import EmbeddingAgent
from app.agents.session_memory import SessionMemoryAgent
from app.models.storage import ArticleStorage
from app.models.schemas import ProcessingResponse, SearchResponse, SearchResult, LogEntry

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app/data/logs/agent.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class Orchestrator:
    """
    Central orchestrator that coordinates all agents in the system.
    Manages workflow, error handling, and observability.
    """
    
    def __init__(self):
        """Initialize all agents and storage."""
        logger.info("Initializing Orchestrator...")
        
        # Initialize agents
        self.web_scraper = WebScraperAgent()
        self.llm_agent = LLMAgent()
        self.embedding_agent = EmbeddingAgent()
        self.session_memory = SessionMemoryAgent()
        
        # Initialize storage
        self.storage = ArticleStorage()
        
        # Logs for observability
        self.logs: List[LogEntry] = []
        
        logger.info("Orchestrator initialized successfully")
    
    def _log_event(self, agent: str, action: str, status: str, 
                   details: Dict, user_id: str = None):
        """Log an event for observability."""
        log_entry = LogEntry(
            timestamp=datetime.now(),
            agent=agent,
            action=action,
            status=status,
            details=details,
            user_id=user_id
        )
        self.logs.append(log_entry)
        logger.info(f"[{agent}] {action}: {status}")
    
    async def process_url(self, url: str, user_id: str) -> ProcessingResponse:
        """
        Main workflow: Process a URL through all agents.
        
        Workflow:
        1. Scrape content (Web Scraper Agent)
        2. Summarize text (LLM Agent)
        3. Generate tags (LLM Agent)
        4. Generate embedding (Embedding Agent)
        5. Store everything (Storage)
        6. Update session (Session Memory Agent)
        
        Args:
            url: URL to process
            user_id: User identifier
            
        Returns:
            ProcessingResponse with results
        """
        logger.info(f"Processing URL for user {user_id}: {url}")
        
        try:
            # Step 1: Scrape content
            self._log_event("WebScraperAgent", "scrape_url", "started", {"url": url}, user_id)
            scrape_result = await self.web_scraper.scrape(url)
            
            if not scrape_result.get("success"):
                self._log_event("WebScraperAgent", "scrape_url", "failed", 
                              {"url": url, "error": scrape_result.get("error")}, user_id)
                return ProcessingResponse(
                    status="error",
                    article_id="",
                    url=url,
                    summary="",
                    tags=[],
                    message=f"Failed to scrape URL: {scrape_result.get('error')}"
                )
            
            self._log_event("WebScraperAgent", "scrape_url", "success", 
                          {"url": url, "word_count": scrape_result["word_count"]}, user_id)
            
            # Step 2: Summarize
            self._log_event("LLMAgent", "summarize", "started", {}, user_id)
            summary = await self.llm_agent.summarize(scrape_result["text"])
            self._log_event("LLMAgent", "summarize", "success", 
                          {"summary_length": len(summary)}, user_id)
            
            # Step 3: Generate tags
            self._log_event("LLMAgent", "generate_tags", "started", {}, user_id)
            tags = await self.llm_agent.generate_tags(scrape_result["title"], summary)
            self._log_event("LLMAgent", "generate_tags", "success", 
                          {"tags": tags}, user_id)
            
            # Step 4: Generate embedding
            self._log_event("EmbeddingAgent", "generate_embedding", "started", {}, user_id)
            embedding_text = f"{scrape_result['title']} {summary}"
            embedding = await self.embedding_agent.generate_embedding(embedding_text)
            self._log_event("EmbeddingAgent", "generate_embedding", "success", 
                          {"embedding_dim": len(embedding)}, user_id)
            
            # Step 5: Store everything
            self._log_event("Storage", "store_article", "started", {}, user_id)
            article_id = self.storage.store_article(
                url=url,
                title=scrape_result["title"],
                summary=summary,
                tags=tags,
                embedding=embedding,
                user_id=user_id,
                word_count=scrape_result["word_count"]
            )
            self._log_event("Storage", "store_article", "success", 
                          {"article_id": article_id}, user_id)
            
            # Step 6: Update session memory
            self._log_event("SessionMemoryAgent", "update_session", "started", {}, user_id)
            self.session_memory.update_session(user_id, "url_processed", {
                "url": url,
                "title": scrape_result["title"],
                "tags": tags
            })
            self._log_event("SessionMemoryAgent", "update_session", "success", {}, user_id)
            
            logger.info(f"Successfully processed URL {url} -> article {article_id}")
            
            return ProcessingResponse(
                status="success",
                article_id=article_id,
                url=url,
                summary=summary,
                tags=tags,
                message=f"Successfully processed article: {scrape_result['title']}"
            )
            
        except Exception as e:
            logger.error(f"Error processing URL {url}: {e}")
            self._log_event("Orchestrator", "process_url", "error", 
                          {"url": url, "error": str(e)}, user_id)
            return ProcessingResponse(
                status="error",
                article_id="",
                url=url,
                summary="",
                tags=[],
                message=f"Error processing URL: {str(e)}"
            )
    
    async def semantic_search(self, query: str, user_id: str, top_k: int = 5) -> SearchResponse:
        """
        Perform semantic search across user's articles.
        
        Args:
            query: Search query
            user_id: User identifier
            top_k: Number of results
            
        Returns:
            SearchResponse with results and context
        """
        logger.info(f"Semantic search for user {user_id}: {query}")
        
        try:
            # Update session with query
            self.session_memory.update_session(user_id, "query", {"query": query})
            
            # Generate query embedding (using query-specific method)
            self._log_event("EmbeddingAgent", "generate_query_embedding", "started", 
                          {"query": query}, user_id)
            query_embedding = await self.embedding_agent.generate_query_embedding(query)
            self._log_event("EmbeddingAgent", "generate_query_embedding", "success", {}, user_id)
            
            # Search storage
            self._log_event("Storage", "semantic_search", "started", 
                          {"top_k": top_k}, user_id)
            articles = self.storage.search_by_embedding(query_embedding, user_id, top_k)
            self._log_event("Storage", "semantic_search", "success", 
                          {"results_count": len(articles)}, user_id)
            
            # Get session context
            session_context = self.session_memory.get_session_context(user_id)
            
            # Generate context-aware summary using LLM
            context_summary = None
            if articles:
                self._log_event("LLMAgent", "answer_query", "started", {}, user_id)
                context_summary = await self.llm_agent.answer_query(
                    query, articles, session_context
                )
                self._log_event("LLMAgent", "answer_query", "success", {}, user_id)
            
            # Format results
            from datetime import datetime
            search_results = [
                SearchResult(
                    article_id=article["article_id"],
                    url=article["url"],
                    title=article["title"],
                    summary=article["summary"],
                    tags=article["tags"],
                    similarity_score=article["similarity_score"],
                    created_at=datetime.fromisoformat(article["created_at"]) if isinstance(article["created_at"], str) else article["created_at"]
                )
                for article in articles
            ]
            
            logger.info(f"Search completed with {len(search_results)} results")
            
            return SearchResponse(
                query=query,
                results=search_results,
                context_summary=context_summary
            )
            
        except Exception as e:
            logger.error(f"Error in semantic search: {e}")
            self._log_event("Orchestrator", "semantic_search", "error", 
                          {"query": query, "error": str(e)}, user_id)
            return SearchResponse(
                query=query,
                results=[],
                context_summary=f"Error performing search: {str(e)}"
            )
    
    def get_logs(self, limit: int = 50) -> List[Dict]:
        """
        Get recent logs for observability.
        
        Args:
            limit: Maximum number of logs to return
            
        Returns:
            List of log entries
        """
        recent_logs = self.logs[-limit:]
        return [log.model_dump() for log in recent_logs]
    
    def get_system_stats(self) -> Dict:
        """Get system-wide statistics."""
        storage_stats = self.storage.get_storage_stats()
        
        return {
            "storage": storage_stats,
            "total_logs": len(self.logs),
            "agents": {
                "web_scraper": "active",
                "llm_agent": "active" if self.llm_agent.model else "fallback_mode",
                "embedding_agent": "active",
                "session_memory": "active"
            }
        }
