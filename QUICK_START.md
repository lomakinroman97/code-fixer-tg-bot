# 🚀 Быстрый запуск CodeFixer Telegram Bot

## 📋 Предварительные требования

1. **Python 3.9+** установлен
2. **Telegram Bot Token** получен от @BotFather
3. **CodeFixerAgent сервер** запущен и доступен

## ⚡ Быстрый запуск (5 минут)

### 1. Настройка конфигурации

```bash
# Скопируйте пример конфигурации
cp config.env.example .env

# Отредактируйте .env файл
nano .env
```

**Обязательные настройки в .env:**
```env
TELEGRAM_BOT_TOKEN=8202296380:AAGwwXrd79PqMAyxi3xbB01opy16zlAO5F0
CODEFIXER_AGENT_URL=http://localhost:8000
CODEFIXER_AGENT_TIMEOUT=60
LOG_LEVEL=INFO
```

### 2. Установка зависимостей

```bash
# Создайте виртуальное окружение
python3 -m venv venv

# Активируйте его
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate     # Windows

# Установите зависимости
pip install -r requirements.txt
```

### 3. Запуск бота

#### Вариант A: Автоматический запуск (рекомендуется)
```bash
# Сделайте скрипт исполняемым
chmod +x run_bot.sh

# Запустите бота
./run_bot.sh start

# Проверьте статус
./run_bot.sh status

# Посмотрите логи
./run_bot.sh logs
```

#### Вариант B: Ручной запуск
```bash
# Активируйте виртуальное окружение
source venv/bin/activate

# Запустите бота
python bot.py
```

### 4. Остановка бота

```bash
# Автоматический способ
./run_bot.sh stop

# Ручной способ (если запущен в фоне)
ps aux | grep bot.py
kill <PID>
```

## 🧪 Тестирование

### Проверка компонентов
```bash
python test_bot.py
```

### Проверка в Telegram
1. Найдите вашего бота в Telegram
2. Отправьте команду `/start`
3. Нажмите "🔧 Исправить баг"
4. Следуйте инструкциям

## 🔧 Управление ботом

### Основные команды скрипта
```bash
./run_bot.sh start    # Запуск
./run_bot.sh stop     # Остановка
./run_bot.sh restart  # Перезапуск
./run_bot.sh status   # Статус
./run_bot.sh logs     # Просмотр логов
```

### Основные команды бота
- `/start` - Приветствие
- `/help` - Справка
- `/cancel` - Отмена операции

## 🐛 Устранение проблем

### Бот не запускается
```bash
# Проверьте логи
./run_bot.sh logs

# Проверьте конфигурацию
python test_bot.py
```

### Сервер недоступен
```bash
# Проверьте доступность CodeFixerAgent
curl http://localhost:8000/health
```

### Проблемы с зависимостями
```bash
# Пересоздайте виртуальное окружение
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 📱 Использование

1. **Запустите бота** командой `/start`
2. **Выберите "🔧 Исправить баг"**
3. **Укажите путь к файлу** (например: `src/main.py`)
4. **Опишите проблему** подробно
5. **Получите исправленный код**

## 🔒 Безопасность

- ✅ Валидация путей к файлам
- ✅ Фильтрация опасных символов
- ✅ Проверка доступности сервера
- ✅ Логирование всех операций

## 📊 Мониторинг

- **Логи:** `logs/bot.log`
- **PID файл:** `bot.pid`
- **Статус:** `./run_bot.sh status`

---

**🎯 Готово!** Ваш бот должен работать и отвечать на команды в Telegram.

**📞 Нужна помощь?** Проверьте логи или создайте issue в репозитории.
