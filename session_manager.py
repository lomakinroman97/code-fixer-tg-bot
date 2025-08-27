from typing import Dict, Optional
from models import UserSession

class SessionManager:
    """Менеджер сессий пользователей"""
    
    def __init__(self):
        self.sessions: Dict[int, UserSession] = {}
    
    def get_session(self, user_id: int) -> UserSession:
        """Получает или создает сессию пользователя"""
        if user_id not in self.sessions:
            self.sessions[user_id] = UserSession(user_id=user_id)
        return self.sessions[user_id]
    
    def update_state(self, user_id: int, state: str) -> None:
        """Обновляет состояние пользователя"""
        session = self.get_session(user_id)
        session.state = state
    
    def set_file_path(self, user_id: int, file_path: str) -> None:
        """Устанавливает путь к файлу для пользователя"""
        session = self.get_session(user_id)
        session.file_path = file_path
    
    def set_bug_description(self, user_id: int, bug_description: str) -> None:
        """Устанавливает описание бага для пользователя"""
        session = self.get_session(user_id)
        session.bug_description = bug_description
    
    def reset_session(self, user_id: int) -> None:
        """Сбрасывает сессию пользователя"""
        if user_id in self.sessions:
            self.sessions[user_id] = UserSession(user_id=user_id)
    
    def get_current_data(self, user_id: int) -> tuple[Optional[str], Optional[str]]:
        """Получает текущие данные пользователя"""
        session = self.get_session(user_id)
        return session.file_path, session.bug_description
    
    def is_waiting_for_input(self, user_id: int) -> bool:
        """Проверяет, ожидает ли бот ввода от пользователя"""
        session = self.get_session(user_id)
        return session.state in ["WAITING_FILE_PATH", "WAITING_BUG_DESCRIPTION"]
