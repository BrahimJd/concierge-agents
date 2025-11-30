"""
Web Scraper Agent: Extracts article content from URLs.
Uses newspaper3k for robust article extraction and BeautifulSoup as fallback.
"""
import requests
from bs4 import BeautifulSoup
from newspaper import Article
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class WebScraperAgent:
    """
    Agent responsible for extracting clean text content from web URLs.
    Design choice: Use newspaper3k for article-specific extraction with BeautifulSoup fallback.
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (compatible; ConciergeBot/1.0)'
        })
        logger.info("WebScraperAgent initialized")
    
    async def scrape(self, url: str) -> Dict[str, any]:
        """
        Scrape content from URL and return structured data.
        
        Args:
            url: The URL to scrape
            
        Returns:
            Dict containing title, text, authors, publish_date, etc.
        """
        logger.info(f"Scraping URL: {url}")
        
        try:
            # Primary method: newspaper3k (optimized for articles)
            article = Article(url)
            article.download()
            article.parse()
            
            result = {
                "success": True,
                "url": url,
                "title": article.title or "Untitled",
                "text": article.text,
                "authors": article.authors,
                "publish_date": article.publish_date,
                "top_image": article.top_image,
                "word_count": len(article.text.split()),
                "method": "newspaper3k"
            }
            
            logger.info(f"Successfully scraped {url} using newspaper3k")
            return result
            
        except Exception as e:
            logger.warning(f"Newspaper3k failed for {url}: {e}. Trying BeautifulSoup fallback...")
            
            # Fallback method: BeautifulSoup
            try:
                response = self.session.get(url, timeout=10)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract title
                title = soup.find('title')
                title_text = title.get_text() if title else "Untitled"
                
                # Extract text from common article tags
                paragraphs = soup.find_all(['p', 'article', 'div'])
                text = ' '.join([p.get_text() for p in paragraphs])
                
                result = {
                    "success": True,
                    "url": url,
                    "title": title_text.strip(),
                    "text": text.strip(),
                    "authors": [],
                    "publish_date": None,
                    "top_image": None,
                    "word_count": len(text.split()),
                    "method": "beautifulsoup"
                }
                
                logger.info(f"Successfully scraped {url} using BeautifulSoup")
                return result
                
            except Exception as e2:
                logger.error(f"All scraping methods failed for {url}: {e2}")
                return {
                    "success": False,
                    "url": url,
                    "error": str(e2)
                }
    
    def validate_url(self, url: str) -> bool:
        """Validate if URL is reachable."""
        try:
            response = self.session.head(url, timeout=5, allow_redirects=True)
            return response.status_code == 200
        except:
            return False
