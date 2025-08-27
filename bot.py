import os
import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
import requests

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Конфигурация
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
CODEFIXER_AGENT_URL = os.getenv('CODEFIXER_AGENT_URL', 'http://localhost:8080')
CODEFIXER_AGENT_TIMEOUT = int(os.getenv('CODEFIXER_AGENT_TIMEOUT', '60'))

# Отключаем прокси для requests
os.environ['HTTP_PROXY'] = ''
os.environ['HTTPS_PROXY'] = ''
os.environ['http_proxy'] = ''
os.environ['https_proxy'] = ''

# Создаем сессию requests без прокси
import requests
session = requests.Session()
session.proxies = {}
requests.Session = lambda: session

# Хранение состояний пользователей (простая реализация)
user_states = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start"""
    user_id = update.effective_user.id
    user_states[user_id] = "IDLE"
    
    welcome_message = """🤖 **CodeFixer Bot - исправление багов в коде**

🔧 **Что я умею:**
• Исправлять баги в коде через CodeFixerAgent
• Работать с файлами вашего проекта
• Общаться на русском и английском языках

📋 **Доступные команды:**
• `/fix` - Начать исправление бага
• `/help` - Показать справку
• `/status` - Проверить статус сервера
• `/cancel` - Отменить текущую операцию

🚀 **Нажмите кнопку ниже для начала работы:**"""

    keyboard = [
        [InlineKeyboardButton("🔧 Исправить баг", callback_data="start_fix")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(welcome_message, parse_mode='Markdown', reply_markup=reply_markup)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /help"""
    help_text = """📚 **Справка по командам:**

🔧 **/fix** - Начать процесс исправления бага
❓ **/help** - Показать эту справку
📊 **/status** - Проверить доступность CodeFixerAgent
❌ **/cancel** - Отменить текущую операцию

📝 **Процесс исправления:**
1. Укажите путь к файлу
2. Опишите проблему
3. Получите исправленный код

💡 **Примеры путей к файлам:**
• `app/src/main/java/com/example/MyClass.java`
• `src/main.py`
• `src/components/Button.js`
• `app/src/main/java/com/example/ui/components/LoadingIndicator.kt`

🔧 **Техническая информация:**
• Сервер: `{server_url}`
• Таймаут: {timeout} сек""".format(
        server_url=CODEFIXER_AGENT_URL,
        timeout=CODEFIXER_AGENT_TIMEOUT
    )
    
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def cancel_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /cancel"""
    user_id = update.effective_user.id
    if user_id in user_states:
        user_states[user_id] = "IDLE"
    
    message = "✅ Операция отменена. Сессия сброшена."
    if update.message:
        await update.message.reply_text(message, reply_markup=get_main_menu_keyboard())
    elif update.callback_query:
        await update.callback_query.edit_message_text(message, reply_markup=get_main_menu_keyboard())

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /status"""
    await update.message.reply_text("🔍 Проверяю статус сервера...")
    
    try:
        response = requests.get(f"{CODEFIXER_AGENT_URL}/health", timeout=10)
        if response.status_code == 200:
            text = response.text
            if text.strip() == "OK":
                status_message = f"""✅ **Сервер CodeFixerAgent доступен!**

🌐 **URL:** `{CODEFIXER_AGENT_URL}`
📊 **Статус:** Работает нормально
⏱️ **Ответ:** {text.strip()}"""
            else:
                status_message = f"""⚠️ **Сервер отвечает, но статус неожиданный**

🌐 **URL:** `{CODEFIXER_AGENT_URL}`
📊 **Статус:** Неопределенный
⏱️ **Ответ:** {text.strip()}"""
        else:
            status_message = f"""❌ **Сервер недоступен**

🌐 **URL:** `{CODEFIXER_AGENT_URL}`
📊 **Статус:** Ошибка {response.status_code}
⏱️ **Ответ:** {response.text}"""
    except Exception as e:
        status_message = f"""❌ **Ошибка подключения к серверу**

🌐 **URL:** `{CODEFIXER_AGENT_URL}`
📊 **Статус:** Недоступен
⏱️ **Ошибка:** {str(e)}"""
    
    await update.message.reply_text(status_message, parse_mode='Markdown')

async def start_fix_process(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Начинает процесс исправления бага"""
    user_id = update.effective_user.id
    
    # Проверяем доступность сервера
    try:
        response = requests.get(f"{CODEFIXER_AGENT_URL}/health", timeout=10)
        if response.status_code != 200:
            message = "⚠️ Сервер CodeFixerAgent недоступен. Попробуйте позже."
            if update.message:
                await update.message.reply_text(message, reply_markup=get_main_menu_keyboard())
            elif update.callback_query:
                await update.callback_query.edit_message_text(message, reply_markup=get_main_menu_keyboard())
            return
    except Exception:
        message = "⚠️ Сервер CodeFixerAgent недоступен. Попробуйте позже."
        if update.message:
            await update.message.reply_text(message, reply_markup=get_main_menu_keyboard())
        elif update.callback_query:
            await update.callback_query.edit_message_text(message, reply_markup=get_main_menu_keyboard())
        return
    
    user_states[user_id] = "WAITING_FILE_PATH"
    logger.info(f"Пользователь {user_id} переведен в состояние WAITING_FILE_PATH")
    
    message_text = """📁 Укажите путь к файлу, в котором нужно исправить баг.

💡 Примеры:
• app/src/main/java/com/example/MyClass.java
• src/main.py
• src/components/Button.js

❌ Или нажмите 'Отмена' для возврата в главное меню."""
    
    if update.message:
        await update.message.reply_text(message_text, reply_markup=get_cancel_keyboard())
    elif update.callback_query:
        await update.callback_query.edit_message_text(message_text, reply_markup=get_cancel_keyboard())

async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик текстовых сообщений"""
    user_id = update.effective_user.id
    text = update.message.text.strip()
    
    # Обработка команды отмены
    if text == "❌ Отмена":
        await cancel_command(update, context)
        return
    
    # Проверяем состояние пользователя
    if user_id not in user_states:
        user_states[user_id] = "IDLE"
    
    state = user_states[user_id]
    logger.info(f"Пользователь {user_id} в состоянии: {state}, текст: {text}")
    
    if state == "WAITING_FILE_PATH":
        logger.info(f"Обрабатываю путь к файлу: {text}")
        await handle_file_path_input(update, context, text)
    elif state == "WAITING_BUG_DESCRIPTION":
        logger.info(f"Обрабатываю описание бага: {text}")
        await handle_bug_description_input(update, context, text)
    else:
        logger.info(f"Неизвестное состояние: {state}")
        await update.message.reply_text(
            "🤔 Не понимаю, что вы хотите. Используйте команду /help или /fix"
        )

async def handle_file_path_input(update: Update, context: ContextTypes.DEFAULT_TYPE, file_path: str) -> None:
    """Обрабатывает ввод пути к файлу"""
    user_id = update.effective_user.id
    
    # Простая валидация пути к файлу
    if not is_valid_file_path(file_path):
        await update.message.reply_text(
            "❌ Неверный формат пути к файлу. Попробуйте еще раз или нажмите 'Отмена'."
        )
        return
    
    # Сохраняем путь к файлу в контексте
    context.user_data['file_path'] = file_path
    
    user_states[user_id] = "WAITING_BUG_DESCRIPTION"
    
    await update.message.reply_text(
        f"📝 Теперь опишите проблему в файле `{file_path}`.\n\n"
        "💬 Опишите:\n"
        "• Что происходит сейчас?\n"
        "• Что должно происходить?\n"
        "• Какие ошибки возникают?\n\n"
        "❌ Или нажмите 'Отмена' для возврата в главное меню.",
        reply_markup=get_cancel_keyboard(),
        parse_mode='Markdown'
    )

async def handle_bug_description_input(update: Update, context: ContextTypes.DEFAULT_TYPE, description: str) -> None:
    """Обрабатывает ввод описания бага"""
    user_id = update.effective_user.id
    
    if len(description) < 10:
        await update.message.reply_text(
            "❌ Описание слишком короткое. Пожалуйста, опишите проблему подробнее."
        )
        return
    
    # Получаем путь к файлу из контекста
    file_path = context.user_data.get('file_path', '')
    if not file_path:
        await update.message.reply_text(
            "❌ Ошибка: путь к файлу не найден. Начните заново с команды /fix"
        )
        user_states[user_id] = "IDLE"
        return
    
    user_states[user_id] = "PROCESSING"
    
    # Показываем индикатор обработки
    processing_msg = await update.message.reply_text(
        "⏳ Обрабатываю ваш запрос...\n\n"
        "🔄 Отправляю данные в CodeFixerAgent...",
        reply_markup=get_cancel_keyboard()
    )
    
    try:
        # Отправляем запрос на исправление кода
        payload = {
            "file_path": file_path,
            "bug_description": description
        }
        
        headers = {
            "Content-Type": "application/json"
        }
        
        logger.info(f"Отправляем запрос на {CODEFIXER_AGENT_URL}/api/fix")
        logger.info(f"Payload: {payload}")
        
        response = requests.post(
            f"{CODEFIXER_AGENT_URL}/api/fix",
            json=payload,
            headers=headers,
            timeout=CODEFIXER_AGENT_TIMEOUT
        )
        
        if response.status_code == 200:
            result = response.json()
            await handle_fix_response(update, context, result, file_path)
        else:
            error_text = response.text
            await handle_fix_error(update, context, f"Сервер вернул ошибку {response.status_code}: {error_text}")
            
    except requests.exceptions.Timeout:
        await handle_fix_error(update, context, "Превышено время ожидания ответа от сервера")
    except requests.exceptions.RequestException as e:
        await handle_fix_error(update, context, f"Ошибка соединения: {str(e)}")
    except Exception as e:
        logger.error(f"Ошибка при отправке запроса: {e}")
        await handle_fix_error(update, context, f"Ошибка при отправке запроса: {str(e)}")
    finally:
        # Удаляем сообщение об обработке
        try:
            await processing_msg.delete()
        except:
            pass
        
        # Сбрасываем состояние
        user_states[user_id] = "IDLE"
        if 'file_path' in context.user_data:
            del context.user_data['file_path']

async def handle_fix_response(update: Update, context: ContextTypes.DEFAULT_TYPE, result: dict, file_path: str) -> None:
    """Обрабатывает ответ от API"""
    if result.get('status') == 'success':
        fixed_code = result.get('fixed_code', 'Код не предоставлен')
        

        
        success_text = f"""✅ <b>Баг успешно исправлен!</b>

📁 <b>Файл:</b> <code>{file_path}</code>

🔧 <b>Исправленный код:</b>
<code>{fixed_code}</code>

🎉 <b>Код готов к использованию!</b>"""
        
        await update.message.reply_text(
            success_text,
            reply_markup=get_main_menu_keyboard(),
            parse_mode='HTML'
        )
    else:
        error_message = result.get('message', 'Неизвестная ошибка')
        await handle_fix_error(update, context, error_message)

async def handle_fix_error(update: Update, context: ContextTypes.DEFAULT_TYPE, error_message: str) -> None:
    """Обрабатывает ошибку от API"""

    
    error_text = f"""❌ <b>Ошибка при исправлении бага:</b>

⚠️ {error_message}

💡 <b>Попробуйте:</b>
• Проверить правильность пути к файлу
• Уточнить описание проблемы
• Обратиться к администратору"""
    
    await update.message.reply_text(
        error_text,
        reply_markup=get_main_menu_keyboard(),
        parse_mode='HTML'
    )

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик нажатий на кнопки"""
    query = update.callback_query
    await query.answer()
    
    if query.data == "start_fix":
        await start_fix_process(update, context)
    elif query.data == "cancel":
        await cancel_command(update, context)

def get_main_menu_keyboard():
    """Возвращает главное меню"""
    keyboard = [
        [InlineKeyboardButton("🔧 Исправить баг", callback_data="start_fix")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_cancel_keyboard():
    """Возвращает клавиатуру с кнопкой отмены"""
    keyboard = [
        [InlineKeyboardButton("❌ Отмена", callback_data="cancel")]
    ]
    return InlineKeyboardMarkup(keyboard)

def is_valid_file_path(file_path: str) -> bool:
    """Проверяет корректность пути к файлу"""
    if not file_path or len(file_path) > 200:
        return False
    
    # Проверяем наличие расширения
    if '.' not in file_path.split('/')[-1]:
        return False
    
    # Проверяем на опасные символы
    dangerous_chars = ['..', '~', '*', '?', '<', '>', '|', '"', '\\']
    for char in dangerous_chars:
        if char in file_path:
            return False
    
    return True

def main() -> None:
    """Основная функция запуска бота"""
    logger.info("Запуск CodeFixer Telegram Bot...")
    
    # Создаем приложение
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Добавляем обработчики команд
    logger.info("Регистрирую обработчики команд...")
    application.add_handler(CommandHandler("start", start))
    logger.info("✅ /start зарегистрирован")
    application.add_handler(CommandHandler("help", help_command))
    logger.info("✅ /help зарегистрирован")
    application.add_handler(CommandHandler("cancel", cancel_command))
    logger.info("✅ /cancel зарегистрирован")
    application.add_handler(CommandHandler("status", status_command))
    logger.info("✅ /status зарегистрирован")
    application.add_handler(CommandHandler("fix", start_fix_process))
    logger.info("✅ /fix зарегистрирован")
    
    # Обработчик текстовых сообщений
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))
    
    # Обработчик callback-запросов
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Запускаем бота
    logger.info("Бот запущен и готов к работе!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
