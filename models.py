from typing import Optional, Literal
from pydantic import BaseModel, Field

class FixCodeRequest(BaseModel):
    """Модель запроса на исправление кода"""
    file_path: str = Field(..., description="Относительный путь к файлу от корня проекта")
    bug_description: str = Field(..., description="Описание бага на русском или английском языке")

class FixCodeResponse(BaseModel):
    """Модель ответа на запрос исправления кода"""
    status: Literal["success", "error"] = Field(..., description="Статус выполнения")
    fixed_code: Optional[str] = Field(None, description="Исправленный код (при успехе) или null (при ошибке)")
    message: Optional[str] = Field(None, description="Сообщение об ошибке (при ошибке) или null (при успехе)")

class UserSession(BaseModel):
    """Модель сессии пользователя"""
    user_id: int
    state: str = "IDLE"  # IDLE, WAITING_FILE_PATH, WAITING_BUG_DESCRIPTION, PROCESSING
    file_path: Optional[str] = None
    bug_description: Optional[str] = None
