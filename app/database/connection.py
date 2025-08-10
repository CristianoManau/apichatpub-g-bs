import asyncpg
import logging
from contextlib import asynccontextmanager
from typing import Optional
from app.config.settings import settings

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None
    
    async def initialize(self):
        """Inicializa o pool de conexões e cria as tabelas necessárias"""
        try:
            logger.info("Inicializando pool de conexões com PostgreSQL...")
            self.pool = await asyncpg.create_pool(
                settings.DATABASE_URL,
                min_size=settings.DB_MIN_SIZE,
                max_size=settings.DB_MAX_SIZE
            )
            await self._create_tables()
            logger.info("Database inicializado com sucesso.")
        except Exception as e:
            logger.error(f"Erro ao inicializar o banco de dados: {str(e)}")
            raise ValueError(f"Failed to initialize database: {str(e)}")
    
    async def _create_tables(self):
        """Cria as tabelas necessárias se não existirem"""
        if not self.pool:
            raise RuntimeError("Database pool is not initialized")
        async with self.pool.acquire() as conn:
            logger.info("Criando tabela 'messages' se não existir...")
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id SERIAL PRIMARY KEY,
                    contact_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp FLOAT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_contact_id ON messages (contact_id);
            """)
    
    async def close(self):
        """Fecha o pool de conexões"""
        if self.pool:
            logger.info("Fechando pool de conexões...")
            await self.pool.close()
    
    @asynccontextmanager
    async def get_connection(self):
        """Context manager para obter uma conexão do pool"""
        if not self.pool:
            raise RuntimeError("Database pool not initialized")
        async with self.pool.acquire() as conn:
            yield conn

# Instância global do gerenciador de banco de dados
db_manager = DatabaseManager()