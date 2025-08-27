import aiohttp
import asyncio
from typing import Optional
from loguru import logger
from models import FixCodeRequest, FixCodeResponse
from config import config

class CodeFixerClient:
    """Клиент для взаимодействия с CodeFixerAgent API"""
    
    def __init__(self):
        self.base_url = config.CODEFIXER_AGENT_URL.rstrip('/')
        self.timeout = aiohttp.ClientTimeout(total=config.CODEFIXER_AGENT_TIMEOUT)
    
    async def health_check(self) -> bool:
        """Проверка здоровья сервера"""
        try:
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.get(f"{self.base_url}/health") as response:
                    if response.status == 200:
                        text = await response.text()
                        return text.strip() == "OK"
                    return False
        except Exception as e:
            logger.error(f"Ошибка при проверке здоровья сервера: {e}")
            return False
    
    async def fix_code(self, file_path: str, bug_description: str) -> FixCodeResponse:
        """Отправка запроса на исправление кода"""
        request_data = FixCodeRequest(
            file_path=file_path,
            bug_description=bug_description
        )
        
        try:
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.post(
                    f"{self.base_url}/api/fix",
                    json=request_data.model_dump()
                ) as response:
                    
                    if response.status == 200:
                        data = await response.json()
                        return FixCodeResponse(**data)
                    else:
                        error_text = await response.text()
                        logger.error(f"API вернул ошибку {response.status}: {error_text}")
                        return FixCodeResponse(
                            status="error",
                            message=f"Сервер вернул ошибку {response.status}: {error_text}"
                        )
                        
        except asyncio.TimeoutError:
            logger.error("Превышено время ожидания ответа от сервера")
            return FixCodeResponse(
                status="error",
                message="Превышено время ожидания ответа от сервера"
            )
        except Exception as e:
            logger.error(f"Ошибка при отправке запроса: {e}")
            return FixCodeResponse(
                status="error",
                message=f"Ошибка при отправке запроса: {str(e)}"
            )
