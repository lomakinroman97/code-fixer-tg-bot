from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton

def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню бота"""
    keyboard = [
        [KeyboardButton("🔧 Исправить баг"), KeyboardButton("❓ Помощь")],
        [KeyboardButton("📊 Статус сервера"), KeyboardButton("🔄 Сбросить сессию")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False)

def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура с кнопкой отмены"""
    keyboard = [[KeyboardButton("❌ Отмена")]]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)

def get_examples_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура с примерами путей к файлам"""
    keyboard = [
        [
            InlineKeyboardButton("📁 Java файл", callback_data="example:java"),
            InlineKeyboardButton("📁 Python файл", callback_data="example:python")
        ],
        [
            InlineKeyboardButton("📁 JavaScript файл", callback_data="example:javascript"),
            InlineKeyboardButton("📁 Kotlin файл", callback_data="example:kotlin")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_file_type_examples() -> dict:
    """Примеры путей к файлам по типам"""
    return {
        "java": "app/src/main/java/com/example/MyClass.java",
        "python": "src/main.py",
        "javascript": "src/components/Button.js",
        "kotlin": "app/src/main/java/com/example/ui/components/LoadingIndicator.kt"
    }
