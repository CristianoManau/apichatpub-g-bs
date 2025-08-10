import time
from typing import List, Optional
from fastapi import HTTPException
from app.database.connection import db_manager
from app.models.schemas import ConversationMessage
import logging

logger = logging.getLogger(__name__)

async def save_message(contact_id: str, role: str, content: str, timestamp: Optional[float] = None):
    """Salva uma mensagem no banco de dados"""
    if timestamp is None:
        timestamp = time.time()
    
    try:
        async with db_manager.get_connection() as conn:
            await conn.execute(
                """
                INSERT INTO messages (contact_id, role, content, timestamp)
                VALUES ($1, $2, $3, $4)
                """,
                contact_id, role, content, timestamp
            )
    except Exception as e:
        logger.error(f"Erro ao salvar mensagem: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error")

async def get_conversation_history(contact_id: str, max_history: int = 5) -> List[ConversationMessage]:
    """Recupera o histórico de conversa de um contato"""
    try:
        async with db_manager.get_connection() as conn:
            records = await conn.fetch(
                """
                SELECT role, content, timestamp
                FROM messages
                WHERE contact_id = $1
                ORDER BY timestamp DESC
                LIMIT $2
                """,
                contact_id, max_history
            )
            return [
                ConversationMessage(
                    role=record["role"],
                    content=record["content"],
                    timestamp=record["timestamp"]
                )
                for record in reversed(records)
            ]
    except Exception as e:
        logger.error(f"Erro ao recuperar histórico: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error")