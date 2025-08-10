import requests
import logging
from typing import List, Dict, Any
from fastapi import HTTPException
from app.config.settings import settings
from app.models.schemas import ConversationMessage

logger = logging.getLogger(__name__)

class GrokService:
    def __init__(self):
        self.api_url = settings.XAI_API_URL
        self.api_key = settings.GROK_API_KEY
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def _prepare_messages(self, history: List[ConversationMessage]) -> List[Dict[str, Any]]:
        """Prepara as mensagens para envio à API do Grok"""
        messages = [{"role": "system", "content": settings.SYSTEM_PROMPT}]
        
        # Adiciona o histórico da conversa
        for msg in history:
            messages.append({
                "role": msg.role,
                "content": msg.content
            })
        
        return messages
    
    async def generate_response(self, history: List[ConversationMessage]) -> str:
        """Gera uma resposta usando a API do Grok"""
        try:
            messages = self._prepare_messages(history)
            
            payload = {
                "model": "grok-3-mini",
                "messages": messages,
                "max_tokens": settings.MAX_TOKENS
            }
            
            response = requests.post(self.api_url, json=payload, headers=self.headers)
            response.raise_for_status()
            
            ai_response = response.json()["choices"][0]["message"]["content"]
            return ai_response
            
        except requests.exceptions.HTTPError as e:
            if hasattr(e, 'response') and e.response.status_code == 401:
                raise HTTPException(status_code=401, detail="Invalid API Key")
            logger.error(f"Erro HTTP na API do Grok: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro na API do Grok: {str(e)}")
        except Exception as e:
            logger.error(f"Erro no serviço Grok: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")

# Instância global do serviço
grok_service = GrokService()