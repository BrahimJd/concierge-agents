"""
Embedding Agent: Generates vector embeddings using Gemini API.
Design choice: Using Gemini embeddings for consistency, no heavy dependencies like PyTorch.
Gemini's embedding-001 model provides 768-dimensional embeddings optimized for semantic search.
"""
import logging
import numpy as np
from typing import List, Dict
import google.generativeai as genai
import os

logger = logging.getLogger(__name__)


class EmbeddingAgent:
    """
    Agent responsible for generating vector embeddings using Gemini API.
    Optimized for semantic similarity search without heavy ML dependencies.
    """
    
    def __init__(self, model_name: str = "models/embedding-001"):
        """
        Initialize Embedding Agent with Gemini model.
        
        Args:
            model_name: Gemini embedding model (default: embedding-001, 768 dims)
        """
        logger.info(f"Initializing Embedding Agent with Gemini: {model_name}")
        
        # Configure Gemini API
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            logger.warning("GEMINI_API_KEY not found in environment variables")
        else:
            genai.configure(api_key=api_key)
        
        self.model_name = model_name
        self.embedding_dim = 768  # Gemini embedding-001 dimension
        logger.info(f"EmbeddingAgent initialized with {self.embedding_dim}-dim embeddings")
    
    async def generate_embedding(self, text: str) -> np.ndarray:
        """
        Generate embedding vector for a single text using Gemini.
        
        Args:
            text: Input text to embed
            
        Returns:
            Numpy array of embedding vector
        """
        logger.info(f"Generating embedding for text ({len(text)} chars)")
        
        try:
            # Gemini can handle longer texts, but let's be reasonable
            max_length = 10000  # chars
            if len(text) > max_length:
                text = text[:max_length]
            
            result = genai.embed_content(
                model=self.model_name,
                content=text,
                task_type="retrieval_document"  # For document indexing
            )
            
            embedding = np.array(result['embedding'])
            logger.info(f"Generated embedding with shape {embedding.shape}")
            return embedding
            
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            # Return zero vector as fallback
            return np.zeros(self.embedding_dim)
    
    async def generate_embeddings_batch(self, texts: List[str]) -> List[np.ndarray]:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of input texts
            
        Returns:
            List of embedding vectors
        """
        logger.info(f"Generating embeddings for {len(texts)} texts")
        
        embeddings = []
        for text in texts:
            embedding = await self.generate_embedding(text)
            embeddings.append(embedding)
        
        logger.info(f"Generated {len(embeddings)} embeddings")
        return embeddings
    
    async def generate_query_embedding(self, query: str) -> np.ndarray:
        """
        Generate embedding for a search query (uses different task type).
        
        Args:
            query: Search query text
            
        Returns:
            Query embedding vector
        """
        logger.info(f"Generating query embedding ({len(query)} chars)")
        
        try:
            result = genai.embed_content(
                model=self.model_name,
                content=query,
                task_type="retrieval_query"  # Optimized for search queries
            )
            
            embedding = np.array(result['embedding'])
            logger.info("Query embedding generated successfully")
            return embedding
            
        except Exception as e:
            logger.error(f"Query embedding generation failed: {e}")
            return np.zeros(self.embedding_dim)
    
    def compute_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Compute cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Similarity score (0-1)
        """
        try:
            # Cosine similarity
            dot_product = np.dot(embedding1, embedding2)
            norm1 = np.linalg.norm(embedding1)
            norm2 = np.linalg.norm(embedding2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            similarity = dot_product / (norm1 * norm2)
            # Normalize to 0-1 range (cosine similarity is -1 to 1)
            normalized_similarity = (similarity + 1) / 2
            
            logger.debug(f"Computed similarity: {normalized_similarity:.4f}")
            return float(normalized_similarity)
            
        except Exception as e:
            logger.error(f"Similarity computation failed: {e}")
            return 0.0
    
    def find_most_similar(self, query_embedding: np.ndarray, 
                          document_embeddings: List[np.ndarray],
                          top_k: int = 5) -> List[tuple]:
        """
        Find most similar documents to query.
        
        Args:
            query_embedding: Query embedding vector
            document_embeddings: List of document embeddings
            top_k: Number of top results to return
            
        Returns:
            List of (index, similarity_score) tuples, sorted by similarity
        """
        logger.info(f"Finding top {top_k} similar documents from {len(document_embeddings)} candidates")
        
        similarities = []
        for idx, doc_embedding in enumerate(document_embeddings):
            similarity = self.compute_similarity(query_embedding, doc_embedding)
            similarities.append((idx, similarity))
        
        # Sort by similarity (descending)
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        # Return top_k results
        top_results = similarities[:top_k]
        logger.info(f"Top result similarity: {top_results[0][1]:.4f}" if top_results else "No results")
        
        return top_results
