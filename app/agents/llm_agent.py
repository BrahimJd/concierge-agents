"""
LLM Agent: Handles summarization, tagging, and conversational Q&A.
Uses Google Gemini API for advanced language understanding.
Design choice: Use Gemini for strong summarization and context awareness.
"""
import os
import logging
from typing import List, Dict, Optional
import google.generativeai as genai

logger = logging.getLogger(__name__)


class LLMAgent:
    """
    Agent responsible for:
    - Summarizing article content
    - Generating thematic tags
    - Answering user queries with context
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize LLM Agent with Gemini API.
        
        Args:
            api_key: Google Gemini API key (reads from GEMINI_API_KEY env var if not provided)
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-pro')
            logger.info("LLMAgent initialized with Gemini API")
        else:
            self.model = None
            logger.warning("LLMAgent initialized without API key - will use fallback methods")
    
    async def summarize(self, text: str, max_words: int = 150) -> str:
        """
        Generate a concise summary of the article text.
        
        Args:
            text: The full article text
            max_words: Maximum words in summary
            
        Returns:
            Summary string
        """
        logger.info(f"Summarizing text ({len(text)} chars)")
        
        if self.model:
            try:
                prompt = f"""Summarize the following article in {max_words} words or less. 
Focus on the main ideas, key points, and actionable insights. Be concise and clear.

Article:
{text[:4000]}  # Limit input to avoid token limits

Summary:"""
                
                response = self.model.generate_content(prompt)
                summary = response.text.strip()
                logger.info("Summary generated using Gemini")
                return summary
                
            except Exception as e:
                logger.error(f"Gemini summarization failed: {e}")
                return self._fallback_summarize(text, max_words)
        else:
            return self._fallback_summarize(text, max_words)
    
    def _fallback_summarize(self, text: str, max_words: int = 150) -> str:
        """Simple extractive summarization as fallback."""
        sentences = text.split('. ')
        summary_sentences = sentences[:3]  # Take first 3 sentences
        summary = '. '.join(summary_sentences) + '.'
        
        # Truncate to max_words
        words = summary.split()
        if len(words) > max_words:
            summary = ' '.join(words[:max_words]) + '...'
        
        logger.info("Summary generated using fallback method")
        return summary
    
    async def generate_tags(self, title: str, summary: str) -> List[str]:
        """
        Generate thematic tags for the article.
        
        Args:
            title: Article title
            summary: Article summary
            
        Returns:
            List of tags
        """
        logger.info("Generating tags")
        
        if self.model:
            try:
                prompt = f"""Based on the following article title and summary, generate 3-7 relevant thematic tags.
Tags should be single words or short phrases (2-3 words max), representing key topics, themes, or categories.
Return only the tags as a comma-separated list.

Title: {title}
Summary: {summary}

Tags:"""
                
                response = self.model.generate_content(prompt)
                tags_text = response.text.strip()
                tags = [tag.strip() for tag in tags_text.split(',')]
                logger.info(f"Generated {len(tags)} tags using Gemini")
                return tags[:7]  # Limit to 7 tags
                
            except Exception as e:
                logger.error(f"Gemini tag generation failed: {e}")
                return self._fallback_tags(title, summary)
        else:
            return self._fallback_tags(title, summary)
    
    def _fallback_tags(self, title: str, summary: str) -> List[str]:
        """Simple keyword extraction as fallback."""
        from collections import Counter
        import re
        
        # Combine title and summary
        text = f"{title} {summary}".lower()
        
        # Extract words (exclude common stop words)
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
                      'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'be', 'been'}
        words = re.findall(r'\b[a-z]{4,}\b', text)
        words = [w for w in words if w not in stop_words]
        
        # Get most common words
        counter = Counter(words)
        tags = [word for word, count in counter.most_common(5)]
        
        logger.info(f"Generated {len(tags)} tags using fallback method")
        return tags
    
    async def answer_query(self, query: str, context: List[Dict], session_memory: str) -> str:
        """
        Answer user query using retrieved context and session memory.
        
        Args:
            query: User's question
            context: List of relevant articles
            session_memory: User's session context
            
        Returns:
            Answer string
        """
        logger.info(f"Answering query: {query}")
        
        if self.model:
            try:
                # Build context from articles
                articles_context = "\n\n".join([
                    f"Article {i+1}: {article['title']}\nSummary: {article['summary']}"
                    for i, article in enumerate(context)
                ])
                
                prompt = f"""You are a helpful assistant that answers questions based on the user's saved articles.

User's Previous Context:
{session_memory}

Relevant Articles:
{articles_context}

User Question: {query}

Provide a helpful, concise answer based on the articles and context above. If the articles don't contain relevant information, say so politely.

Answer:"""
                
                response = self.model.generate_content(prompt)
                answer = response.text.strip()
                logger.info("Answer generated using Gemini")
                return answer
                
            except Exception as e:
                logger.error(f"Gemini query answering failed: {e}")
                return self._fallback_answer(query, context)
        else:
            return self._fallback_answer(query, context)
    
    def _fallback_answer(self, query: str, context: List[Dict]) -> str:
        """Simple context-based response as fallback."""
        if not context:
            return "I couldn't find relevant articles to answer your question."
        
        # Return summaries of top results
        answer = "Based on your saved articles:\n\n"
        for i, article in enumerate(context[:3]):
            answer += f"{i+1}. {article['title']}: {article['summary'][:100]}...\n\n"
        
        return answer
