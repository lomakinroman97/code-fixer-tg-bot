import os
from typing import Optional
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

class Config:
    """Конфигурация приложения"""
    
    # Telegram Bot
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    
    # CodeFixer Agent
    CODEFIXER_AGENT_URL: str = os.getenv("CODEFIXER_AGENT_URL", "http://localhost:8000")
    CODEFIXER_AGENT_TIMEOUT: int = int(os.getenv("CODEFIXER_AGENT_TIMEOUT", "60"))
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    @classmethod
    def validate(cls) -> bool:
        """Проверяет корректность конфигурации"""
        if not cls.TELEGRAM_BOT_TOKEN:
            raise ValueError("TELEGRAM_BOT_TOKEN не установлен")
        
        if not cls.CODEFIXER_AGENT_URL:
            raise ValueError("CODEFIXER_AGENT_URL не установлен")
        
        return True

# Создаем экземпляр конфигурации
config = Config()
