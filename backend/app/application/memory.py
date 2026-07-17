import logging
from typing import List, Dict, Any, Optional
import litellm
from sqlalchemy.orm import Session
from app.infrastructure.models import MemoryVector
from app.infrastructure.database import SessionLocal

logger = logging.getLogger(__name__)

class MemoryManager:
    def __init__(self, embedding_model: str = "text-embedding-3-small"):
        self.embedding_model = embedding_model

    async def get_embedding(self, text: str) -> List[float]:
        try:
            response = await litellm.aembedding(
                model=self.embedding_model,
                input=text
            )
            return response.data[0]["embedding"]
        except Exception as e:
            logger.error(f"Failed to generate embedding: {e}")
            raise

    async def store_memory(self, agent_id: str, project_id: str, content: str, metadata: Optional[Dict[str, Any]] = None):
        """Stores a new memory vector in the database."""
        embedding = await self.get_embedding(content)
        
        with SessionLocal() as db:
            memory = MemoryVector(
                agent_id=agent_id,
                project_id=project_id,
                content=content,
                metadata_json=metadata or {},
                embedding=embedding
            )
            db.add(memory)
            db.commit()
            db.refresh(memory)
            return memory.id

    async def search_memory(self, project_id: str, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Searches for similar memories within a project using pgvector."""
        query_embedding = await self.get_embedding(query)
        
        with SessionLocal() as db:
            # pgvector's cosine distance operator is `<=>`
            results = db.query(MemoryVector).filter(
                MemoryVector.project_id == project_id
            ).order_by(
                MemoryVector.embedding.cosine_distance(query_embedding)
            ).limit(limit).all()
            
            return [
                {
                    "id": r.id,
                    "agent_id": r.agent_id,
                    "content": r.content,
                    "metadata": r.metadata_json,
                    "created_at": r.created_at.isoformat()
                } for r in results
            ]

memory_manager = MemoryManager()
