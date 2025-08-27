#!/usr/bin/env python3
"""
Тестовый файл для проверки основных компонентов CodeFixer Telegram Bot
"""

import asyncio
import sys
import os

# Добавляем текущую директорию в путь для импорта
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import config
from models import FixCodeRequest, FixCodeResponse, UserSession
from session_manager import SessionManager
from codefixer_client import CodeFixerClient

async def test_config():
    """Тестирует конфигурацию"""
    print("🔧 Тестирование конфигурации...")
    try:
        config.validate()
        print("✅ Конфигурация корректна")
        print(f"   Telegram Bot Token: {'*' * 10}{config.TELEGRAM_BOT_TOKEN[-4:] if config.TELEGRAM_BOT_TOKEN else 'НЕ УСТАНОВЛЕН'}")
        print(f"   CodeFixer Agent URL: {config.CODEFIXER_AGENT_URL}")
        print(f"   Timeout: {config.CODEFIXER_AGENT_TIMEOUT} сек")
        print(f"   Log Level: {config.LOG_LEVEL}")
        return True
    except Exception as e:
        print(f"❌ Ошибка конфигурации: {e}")
        return False

async def test_models():
    """Тестирует модели данных"""
    print("\n📊 Тестирование моделей данных...")
    try:
        # Тест FixCodeRequest
        request = FixCodeRequest(
            file_path="src/main.py",
            bug_description="Функция не возвращает ожидаемый результат"
        )
        print("✅ FixCodeRequest создан успешно")
        
        # Тест FixCodeResponse
        response = FixCodeResponse(
            status="success",
            fixed_code="def fixed_function():\n    return 'expected_result'",
            message=None
        )
        print("✅ FixCodeResponse создан успешно")
        
        # Тест UserSession
        session = UserSession(user_id=12345)
        print("✅ UserSession создан успешно")
        
        return True
    except Exception as e:
        print(f"❌ Ошибка моделей: {e}")
        return False

async def test_session_manager():
    """Тестирует менеджер сессий"""
    print("\n👥 Тестирование менеджера сессий...")
    try:
        manager = SessionManager()
        
        # Тест создания сессии
        session = manager.get_session(12345)
        print("✅ Сессия создана успешно")
        
        # Тест обновления состояния
        manager.update_state(12345, "WAITING_FILE_PATH")
        session = manager.get_session(12345)
        assert session.state == "WAITING_FILE_PATH"
        print("✅ Состояние обновлено успешно")
        
        # Тест установки данных
        manager.set_file_path(12345, "src/main.py")
        manager.set_bug_description(12345, "Тестовое описание бага")
        
        file_path, bug_description = manager.get_current_data(12345)
        assert file_path == "src/main.py"
        assert bug_description == "Тестовое описание бага"
        print("✅ Данные установлены успешно")
        
        # Тест сброса сессии
        manager.reset_session(12345)
        session = manager.get_session(12345)
        assert session.state == "IDLE"
        assert session.file_path is None
        assert session.bug_description is None
        print("✅ Сессия сброшена успешно")
        
        return True
    except Exception as e:
        print(f"❌ Ошибка менеджера сессий: {e}")
        return False

async def test_codefixer_client():
    """Тестирует клиент CodeFixer"""
    print("\n🌐 Тестирование клиента CodeFixer...")
    try:
        client = CodeFixerClient()
        print("✅ Клиент создан успешно")
        
        # Тест проверки здоровья сервера
        print("   Проверяю доступность сервера...")
        is_healthy = await client.health_check()
        
        if is_healthy:
            print("✅ Сервер CodeFixerAgent доступен")
        else:
            print("⚠️ Сервер CodeFixerAgent недоступен (это нормально для тестирования)")
        
        return True
    except Exception as e:
        print(f"❌ Ошибка клиента: {e}")
        return False

async def run_all_tests():
    """Запускает все тесты"""
    print("🧪 Запуск тестов CodeFixer Telegram Bot\n")
    
    tests = [
        test_config,
        test_models,
        test_session_manager,
        test_codefixer_client
    ]
    
    results = []
    for test in tests:
        try:
            result = await test()
            results.append(result)
        except Exception as e:
            print(f"❌ Критическая ошибка в тесте {test.__name__}: {e}")
            results.append(False)
    
    # Подсчет результатов
    passed = sum(results)
    total = len(results)
    
    print(f"\n📊 Результаты тестирования:")
    print(f"   Пройдено: {passed}/{total}")
    
    if passed == total:
        print("🎉 Все тесты пройдены успешно!")
        return True
    else:
        print("⚠️ Некоторые тесты не пройдены")
        return False

def main():
    """Главная функция"""
    try:
        result = asyncio.run(run_all_tests())
        sys.exit(0 if result else 1)
    except KeyboardInterrupt:
        print("\n🛑 Тестирование прервано пользователем")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
