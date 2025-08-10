import time
from fastapi import APIRouter, HTTPException
from app.models.schemas import Message, ChatResponse
from app.database.operations import save_message, get_conversation_history
from app.services.grok_service import grok_service
from app.config.settings import settings
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def process_message(message: Message):
    """Processa uma mensagem do ManyChat e retorna resposta do Grok"""
    try:
        current_time = time.time()
        
        # Salva a mensagem do usuário
        await save_message(
            contact_id=message.contact_id,
            role="user",
            content=message.message,
            timestamp=current_time
        )
        
        # Recupera o histórico da conversa
        history = await get_conversation_history(
            message.contact_id, 
            max_history=settings.MAX_HISTORY
        )
        
        # Gera resposta usando o Grok
        ai_response = await grok_service.generate_response(history)
        
        # Salva a resposta do assistente
        await save_message(
            contact_id=message.contact_id,
            role="assistant",
            content=ai_response,
            timestamp=time.time()
        )
        
        return ChatResponse(response=ai_response)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro no endpoint /chat: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erro ao processar mensagem: {str(e)}")