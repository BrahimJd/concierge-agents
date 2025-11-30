"""
Session Memory Agent: Maintains per-user context for personalized experience.
Tracks user interactions, preferences, and conversation history.
Design choice: In-memory storage with optional persistence for demo purposes.
"""
import logging
from typing import Dict, List, Optional
from datetime import datetime
from collections import defaultdict

logger = logging.getLogger(__name__)


class SessionMemoryAgent:
    """
    Agent responsible for maintaining user session context.
    Tracks:
    - User queries
    - Processed URLs
    - Interaction patterns
    - Conversation history
    """
    
    def __init__(self):
        """Initialize session memory storage."""
        # Per-user session data
        self.sessions: Dict[str, Dict] = defaultdict(lambda: {
            "queries": [],
            "urls_processed": [],
            "tags_of_interest": set(),
            "created_at": datetime.now(),
            "last_active": datetime.now(),
            "interaction_count": 0
        })
        logger.info("SessionMemoryAgent initialized")
    
    def update_session(self, user_id: str, event_type: str, data: Dict):
        """
        Update user session with new event.
        
        Args:
            user_id: User identifier
            event_type: Type of event (query, url_processed, etc.)
            data: Event data
        """
        logger.info(f"Updating session for user {user_id}: {event_type}")
        
        session = self.sessions[user_id]
        session["last_active"] = datetime.now()
        session["interaction_count"] += 1
        
        if event_type == "query":
            session["queries"].append({
                "query": data.get("query"),
                "timestamp": datetime.now()
            })
            
        elif event_type == "url_processed":
            session["urls_processed"].append({
                "url": data.get("url"),
                "title": data.get("title"),
                "tags": data.get("tags", []),
                "timestamp": datetime.now()
            })
            # Update tags of interest
            for tag in data.get("tags", []):
                session["tags_of_interest"].add(tag)
        
        logger.info(f"Session updated for {user_id}")
    
    def get_session_context(self, user_id: str) -> str:
        """
        Get formatted session context for LLM prompts.
        
        Args:
            user_id: User identifier
            
        Returns:
            Formatted context string
        """
        session = self.sessions[user_id]
        
        # Build context summary
        context_parts = []
        
        # User activity summary
        context_parts.append(f"User {user_id} has processed {len(session['urls_processed'])} articles.")
        
        # Recent queries
        recent_queries = session["queries"][-5:]
        if recent_queries:
            queries_text = ", ".join([q["query"] for q in recent_queries])
            context_parts.append(f"Recent queries: {queries_text}")
        
        # Tags of interest
        if session["tags_of_interest"]:
            tags_text = ", ".join(list(session["tags_of_interest"])[:10])
            context_parts.append(f"Topics of interest: {tags_text}")
        
        # Recent articles
        recent_articles = session["urls_processed"][-3:]
        if recent_articles:
            articles_text = "; ".join([f"{a['title']}" for a in recent_articles])
            context_parts.append(f"Recent articles: {articles_text}")
        
        context = "\n".join(context_parts)
        logger.info(f"Generated context for {user_id}")
        return context
    
    def get_session_stats(self, user_id: str) -> Dict:
        """
        Get session statistics.
        
        Args:
            user_id: User identifier
            
        Returns:
            Dict of statistics
        """
        session = self.sessions[user_id]
        
        stats = {
            "user_id": user_id,
            "total_queries": len(session["queries"]),
            "total_urls_processed": len(session["urls_processed"]),
            "unique_tags": len(session["tags_of_interest"]),
            "created_at": session["created_at"].isoformat(),
            "last_active": session["last_active"].isoformat(),
            "interaction_count": session["interaction_count"]
        }
        
        return stats
    
    def get_personalized_recommendations(self, user_id: str, all_articles: List[Dict]) -> List[Dict]:
        """
        Generate personalized article recommendations based on user's tags of interest.
        
        Args:
            user_id: User identifier
            all_articles: List of all available articles
            
        Returns:
            List of recommended articles
        """
        session = self.sessions[user_id]
        user_tags = session["tags_of_interest"]
        
        if not user_tags:
            return all_articles[:5]  # Return top 5 if no preferences
        
        # Score articles by tag overlap
        scored_articles = []
        for article in all_articles:
            article_tags = set(article.get("tags", []))
            overlap = len(user_tags.intersection(article_tags))
            if overlap > 0:
                scored_articles.append({
                    **article,
                    "relevance_score": overlap
                })
        
        # Sort by relevance
        scored_articles.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        logger.info(f"Generated {len(scored_articles)} recommendations for {user_id}")
        return scored_articles[:5]
    
    def clear_session(self, user_id: str):
        """Clear session data for a user."""
        if user_id in self.sessions:
            del self.sessions[user_id]
            logger.info(f"Cleared session for {user_id}")
