from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.routes import chat
from app.database.connection import db_manager
import logging
from fastapi.middleware.cors import CORSMiddleware

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerencia o ciclo de vida da aplicação"""
    # Startup
    await db_manager.initialize()
    yield
    # Shutdown
    await db_manager.close()

def create_app() -> FastAPI:
    """Factory function para criar a aplicação FastAPI"""
    app = FastAPI(
        title="ManyChat-Central de Bombas Integration API",
        description="API to receive messages from ManyChat, process with xAI's Grok API as Central de Bombas assistant with conversation history, and return responses",
        version="1.3.0",
        lifespan=lifespan
    )
    app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://webchat-production-3124.up.railway.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
    
    # Inclui os roteadores
    app.include_router(chat.router)
    
    return app

# Instância da aplicação
app = create_app()